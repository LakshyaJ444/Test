from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from ..db import get_db
from ..models import Theater
from ..schemas import TheaterCreate, TheaterUpdate, TheaterOut

router = APIRouter(prefix="/theaters", tags=["Theaters"])

@router.post("", response_model=TheaterOut)
def create_theater(payload: TheaterCreate, db: Session = Depends(get_db)):
    theater = Theater(**payload.model_dump())
    db.add(theater)
    db.commit()
    db.refresh(theater)
    return theater

@router.get("", response_model=list[TheaterOut])
def list_theaters(db: Session = Depends(get_db)):
    res = db.execute(select(Theater).order_by(Theater.name))
    return res.scalars().all()

@router.get("/{theater_id}", response_model=TheaterOut)
def get_theater(theater_id: int, db: Session = Depends(get_db)):
    th = db.get(Theater, theater_id)
    if not th:
        raise HTTPException(404, "Theater not found")
    return th

@router.patch("/{theater_id}", response_model=TheaterOut)
def update_theater(theater_id: int, payload: TheaterUpdate, db: Session = Depends(get_db)):
    th = db.get(Theater, theater_id)
    if not th:
        raise HTTPException(404, "Theater not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(th, k, v)
    db.commit()
    db.refresh(th)
    return th

@router.delete("/{theater_id}")
def delete_theater(theater_id: int, db: Session = Depends(get_db)):
    th = db.get(Theater, theater_id)
    if not th:
        raise HTTPException(404, "Theater not found")
    db.delete(th)
    db.commit()
    return {"ok": True}
