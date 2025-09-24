from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from ..db import get_db
from ..models import Booking, Show
from ..schemas import AnalyticsQuery, AnalyticsOut

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.post("/movie", response_model=AnalyticsOut)
def movie_analytics(payload: AnalyticsQuery, db: Session = Depends(get_db)):
    shows = db.execute(select(Show.id).where(Show.movie_id == payload.movie_id)).scalars().all()
    if not shows:
        return AnalyticsOut(movie_id=payload.movie_id, total_tickets=0, gmv_cents=0)

    total_tickets = db.execute(
        select(func.coalesce(func.sum(Booking.num_seats), 0))
        .where(Booking.show_id.in_(shows))
        .where(Booking.created_at >= payload.start)
        .where(Booking.created_at <= payload.end)
        .where(Booking.status == "CONFIRMED")
    ).scalar_one()

    gmv = db.execute(
        select(func.coalesce(func.sum(Booking.total_price_cents), 0))
        .where(Booking.show_id.in_(shows))
        .where(Booking.created_at >= payload.start)
        .where(Booking.created_at <= payload.end)
        .where(Booking.status == "CONFIRMED")
    ).scalar_one()

    return AnalyticsOut(movie_id=payload.movie_id, total_tickets=int(total_tickets or 0), gmv_cents=int(gmv or 0))
