from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from ..db import get_db
from ..models import Show, Movie, Hall, SeatRow, Booking, BookingSeat
from ..schemas import ShowCreate, ShowOut, ShowAvailabilityOut, RowAvailability
from ..seat_utils import aisle_seat_positions

router = APIRouter(prefix="/shows", tags=["Shows"])

@router.post("", response_model=ShowOut)
def create_show(payload: ShowCreate, db: Session = Depends(get_db)):
    movie = db.get(Movie, payload.movie_id)
    hall = db.get(Hall, payload.hall_id)
    if not movie or not hall:
        raise HTTPException(404, "Movie or Hall not found")
    price = payload.price_cents if payload.price_cents is not None else movie.price_cents
    show = Show(movie_id=movie.id, hall_id=hall.id, start_time=payload.start_time, price_cents=price)
    db.add(show)
    db.commit()
    db.refresh(show)
    return show

@router.get("", response_model=list[ShowOut])
def list_shows(db: Session = Depends(get_db)):
    res = db.execute(select(Show).order_by(Show.start_time))
    return res.scalars().all()

@router.get("/{show_id}", response_model=ShowOut)
def get_show(show_id: int, db: Session = Depends(get_db)):
    show = db.get(Show, show_id)
    if not show:
        raise HTTPException(404, "Show not found")
    return show

@router.get("/{show_id}/availability", response_model=ShowAvailabilityOut)
def show_availability(show_id: int, db: Session = Depends(get_db)):
    show = db.get(Show, show_id)
    if not show:
        raise HTTPException(404, "Show not found")
    rows = db.execute(select(SeatRow).where(SeatRow.hall_id == show.hall_id).order_by(SeatRow.row_number)).scalars().all()
    booked = db.execute(
        select(SeatRow.id, SeatRow.row_number, BookingSeat.seat_number)
        .join(Booking, Booking.id == BookingSeat.booking_id)
        .join(SeatRow, SeatRow.id == BookingSeat.row_id)
        .where(Booking.show_id == show.id)
    ).all()

    row_to_booked = {}
    for row_id, row_num, seat_num in booked:
        row_to_booked.setdefault(row_id, set()).add(seat_num)

    out_rows = []
    for r in rows:
        booked_set = row_to_booked.get(r.id, set())
        all_seats = list(range(1, r.seats_in_row + 1))
        empty = [s for s in all_seats if s not in booked_set]
        aisles = aisle_seat_positions(r.seats_in_row)
        out_rows.append(RowAvailability(
            row_id=r.id,
            row_number=r.row_number,
            seats_in_row=r.seats_in_row,
            booked=sorted(list(booked_set)),
            empty=empty,
            aisle_seats=aisles
        ))
    return ShowAvailabilityOut(show_id=show.id, hall_id=show.hall_id, rows=out_rows)
