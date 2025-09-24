from typing import List, Optional, Tuple
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from ..db import get_db
from ..models import Show, SeatRow, Booking, BookingSeat
from ..schemas import BookingRequest, BookingOut, BookingSeatOut, SuggestionRequest, SuggestionOut, SuggestionShow

router = APIRouter(prefix="/bookings", tags=["Bookings"])

def find_contiguous_segment(empty_seats: List[int], group_size: int) -> Optional[List[int]]:
    if group_size <= 0:
        return None
    if not empty_seats:
        return None
    start = 0
    for i in range(1, len(empty_seats) + 1):
        if i == len(empty_seats) or empty_seats[i] != empty_seats[i-1] + 1:
            run_len = i - start
            if run_len >= group_size:
                return list(range(empty_seats[start], empty_seats[start] + group_size))
            start = i
    return None

def choose_seats_for_group(db: Session, show: Show, group_size: int, preferred_row_number: Optional[int]) -> List[Tuple[int, int]]:
    rows = db.execute(select(SeatRow).where(SeatRow.hall_id == show.hall_id).order_by(SeatRow.row_number)).scalars().all()
    _ = db.execute(
        select(BookingSeat)
        .join(Booking, Booking.id == BookingSeat.booking_id)
        .where(Booking.show_id == show.id)
        .with_for_update()
    ).all()

    row_to_booked = {}
    booked_rows = db.execute(
        select(SeatRow.id, BookingSeat.seat_number)
        .join(Booking, Booking.id == BookingSeat.booking_id)
        .join(SeatRow, SeatRow.id == BookingSeat.row_id)
        .where(Booking.show_id == show.id)
    ).all()
    for row_id, seat_num in booked_rows:
        row_to_booked.setdefault(row_id, set()).add(seat_num)

    def try_row(r: SeatRow) -> Optional[List[int]]:
        booked_set = row_to_booked.get(r.id, set())
        empty = [s for s in range(1, r.seats_in_row + 1) if s not in booked_set]
        seg = find_contiguous_segment(empty, group_size)
        return seg

    if preferred_row_number is not None:
        pref = next((r for r in rows if r.row_number == preferred_row_number), None)
        if pref:
            seats = try_row(pref)
            if seats:
                return [(pref.id, s) for s in seats]

    for r in rows:
        seats = try_row(r)
        if seats:
            return [(r.id, s) for s in seats]

    return []

@router.post("", response_model=BookingOut)
def create_booking(payload: BookingRequest, db: Session = Depends(get_db)):
    show = db.get(Show, payload.show_id)
    if not show:
        raise HTTPException(404, "Show not found")

    attempts = 3
    for _ in range(attempts):
        try:
            with db.begin():
                seats_to_book = choose_seats_for_group(db, show, payload.group_size, payload.preferred_row_number)
                if not seats_to_book:
                    raise HTTPException(409, "Not enough contiguous seats for this show")

                booking = Booking(
                    show_id=show.id,
                    num_seats=len(seats_to_book),
                    total_price_cents=len(seats_to_book) * show.price_cents,
                    status="CONFIRMED",
                )
                db.add(booking)
                db.flush()

                for row_id, seat_number in seats_to_book:
                    db.add(BookingSeat(booking_id=booking.id, row_id=row_id, seat_number=seat_number))

            rows_map: dict[int, list[int]] = {}
            row_num_map: dict[int, int] = {}
            for row_id, seat_number in seats_to_book:
                rows_map.setdefault(row_id, []).append(seat_number)
            if rows_map:
                rows = db.execute(select(SeatRow).where(SeatRow.id.in_(list(rows_map.keys())))).scalars().all()
                for r in rows:
                    row_num_map[r.id] = r.row_number

            seats_out = [
                BookingSeatOut(row_id=row_id, row_number=row_num_map.get(row_id, -1), seat_numbers=sorted(seat_nums))
                for row_id, seat_nums in rows_map.items()
            ]
            return BookingOut(
                booking_id=booking.id,
                show_id=show.id,
                num_seats=booking.num_seats,
                total_price_cents=booking.total_price_cents,
                seats=seats_out
            )
        except IntegrityError:
            db.rollback()
            continue
    raise HTTPException(409, "Concurrent booking conflict, please retry")

@router.post("/suggestions", response_model=SuggestionOut)
def booking_suggestions(payload: SuggestionRequest, db: Session = Depends(get_db)):
    show = db.get(Show, payload.show_id)
    if not show:
        raise HTTPException(404, "Show not found")
    shows = db.execute(
        select(Show).where(Show.id != show.id).order_by(Show.start_time)
    ).scalars().all()

    alternatives: list[SuggestionShow] = []
    for s in shows:
        ok = False
        rows = db.execute(select(SeatRow).where(SeatRow.hall_id == s.hall_id)).scalars().all()
        booked_rows = db.execute(
            select(SeatRow.id, BookingSeat.seat_number)
            .join(Booking, Booking.id == BookingSeat.booking_id)
            .join(SeatRow, SeatRow.id == BookingSeat.row_id)
            .where(Booking.show_id == s.id)
        ).all()
        row_to_booked = {}
        for row_id, seat_num in booked_rows:
            row_to_booked.setdefault(row_id, set()).add(seat_num)

        for r in rows:
            booked_set = row_to_booked.get(r.id, set())
            empty = [n for n in range(1, r.seats_in_row + 1) if n not in booked_set]
            seg = find_contiguous_segment(empty, payload.group_size)
            if seg:
                ok = True
                break
        if ok:
            alternatives.append(SuggestionShow(
                show_id=s.id, movie_id=s.movie_id, hall_id=s.hall_id, start_time=s.start_time, price_cents=s.price_cents
            ))
        if len(alternatives) >= payload.limit:
            break

    return SuggestionOut(requested_show_id=show.id, alternatives=alternatives)
