from fastapi import FastAPI
from .db import Base, engine
from .routers import movies, theaters, halls, shows, bookings, analytics

def create_app() -> FastAPI:
    app = FastAPI(title="Movie Booking API", version="1.0.0")

    @app.on_event("startup")
    def on_startup():
        Base.metadata.create_all(bind=engine)

    app.include_router(movies.router)
    app.include_router(theaters.router)
    app.include_router(halls.router)
    app.include_router(shows.router)
    app.include_router(bookings.router)
    app.include_router(analytics.router)

    return app

app = create_app()
