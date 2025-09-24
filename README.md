## Movie Booking API (FastAPI + SQLAlchemy)

- Features:
  - CRUD for movies, theaters, halls (with row layouts), shows
  - Show availability: booked vs empty seats
  - Group booking: contiguous seats without gaps
  - Suggestions when contiguous seats not available
  - Concurrency safety via DB transactions and row-level locks
  - Analytics: tickets and GMV for a movie in a time window
  - Docker + Render deploy files
  - Seed script with sample data

### Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # optionally set DATABASE_URL to Postgres; otherwise defaults to SQLite
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for Swagger UI.

### Seed sample data

```bash
python seed.py
```

### Docker

```bash
docker build -t movie-booking-api .
docker run -p 10000:10000 --env-file .env movie-booking-api
```

### Render

- Create a new Web Service from this repo.
- Set `DATABASE_URL` in Render to your Postgres URL (or use Render’s Managed PostgreSQL and use the Internal Database URL).
- Deploy. Service starts with `uvicorn` as defined in `Dockerfile`.
