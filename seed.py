from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.db import SessionLocal, engine, Base
from app.models import Movie, Theater, Hall, SeatRow, Show

def main():
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        m1 = Movie(title="Inception", duration_min=148, price_cents=1500, rating="PG-13")
        m2 = Movie(title="Interstellar", duration_min=169, price_cents=1800, rating="PG-13")
        db.add_all([m1, m2])
        db.flush()

        t1 = Theater(name="Grand Cinema", city="Metropolis", address="123 Main St")
        db.add(t1)
        db.flush()

        h1 = Hall(theater_id=t1.id, name="Hall A")
        db.add(h1)
        db.flush()

        rows = [
            SeatRow(hall_id=h1.id, row_number=1, seats_in_row=7),
            SeatRow(hall_id=h1.id, row_number=2, seats_in_row=8),
            SeatRow(hall_id=h1.id, row_number=3, seats_in_row=9),
            SeatRow(hall_id=h1.id, row_number=4, seats_in_row=10),
        ]
        db.add_all(rows)
        db.flush()

        now = datetime.utcnow().replace(microsecond=0, second=0)
        s1 = Show(movie_id=m1.id, hall_id=h1.id, start_time=now + timedelta(hours=1), price_cents=m1.price_cents)
        s2 = Show(movie_id=m2.id, hall_id=h1.id, start_time=now + timedelta(hours=4), price_cents=m2.price_cents)
        s3 = Show(movie_id=m1.id, hall_id=h1.id, start_time=now + timedelta(hours=7), price_cents=m1.price_cents)
        db.add_all([s1, s2, s3])

        db.commit()
        print("Seed complete.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    main()
