from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select, delete

from ..db import get_db
from ..models import Hall, SeatRow
from ..schemas import HallCreate, HallUpdate, HallOut, SeatRowOut

router = APIRouter(prefix="/halls", tags=["Halls"])

@router.post("", response_model=HallOut)
def create_hall(payload: HallCreate, db: Session = Depends(get_db)):
    if not payload.rows or any(r.seats_in_row < 6 for r in payload.rows):
        raise HTTPException(400, "Each row must have at least 6 seats")
    hall = Hall(theater_id=payload.theater_id, name=payload.name)
    db.add(hall)
    db.flush()
    for r in payload.rows:
        db.add(SeatRow(hall_id=hall.id, row_number=r.row_number, seats_in_row=r.seats_in_row))
    db.commit()
    db.refresh(hall)
    rows = db.execute(select(SeatRow).where(SeatRow.hall_id == hall.id).order_by(SeatRow.row_number)).scalars().all()
    return HallOut(id=hall.id, theater_id=hall.theater_id, name=hall.name, rows=[SeatRowOut.model_validate(x) for x in rows])

@router.get("", response_model=list[HallOut])
def list_halls(db: Session = Depends(get_db)):
    halls = db.execute(select(Hall)).scalars().all()
    outs = []
    for h in halls:
        rows = db.execute(select(SeatRow).where(SeatRow.hall_id == h.id).order_by(SeatRow.row_number)).scalars().all()
        outs.append(HallOut(id=h.id, theater_id=h.theater_id, name=h.name, rows=[SeatRowOut.model_validate(x) for x in rows]))
    return outs

@router.get("/{hall_id}", response_model=HallOut)
def get_hall(hall_id: int, db: Session = Depends(get_db)):
    h = db.get(Hall, hall_id)
    if not h:
        raise HTTPException(404, "Hall not found")
    rows = db.execute(select(SeatRow).where(SeatRow.hall_id == h.id).order_by(SeatRow.row_number)).scalars().all()
    return HallOut(id=h.id, theater_id=h.theater_id, name=h.name, rows=[SeatRowOut.model_validate(x) for x in rows])

@router.patch("/{hall_id}", response_model=HallOut)
def update_hall(hall_id: int, payload: HallUpdate, db: Session = Depends(get_db)):
    h = db.get(Hall, hall_id)
    if not h:
        raise HTTPException(404, "Hall not found")
    if payload.name is not None:
        h.name = payload.name
    if payload.rows is not None:
        if any(r.seats_in_row < 6 for r in payload.rows):
            raise HTTPException(400, "Each row must have at least 6 seats")
        db.execute(delete(SeatRow).where(SeatRow.hall_id == h.id))
        for r in payload.rows:
            db.add(SeatRow(hall_id=h.id, row_number=r.row_number, seats_in_row=r.seats_in_row))
    db.commit()
    db.refresh(h)
    rows = db.execute(select(SeatRow).where(SeatRow.hall_id == h.id).order_by(SeatRow.row_number)).scalars().all()
    return HallOut(id=h.id, theater_id=h.theater_id, name=h.name, rows=[SeatRowOut.model_validate(x) for x in rows])
