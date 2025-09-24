from __future__ import annotations
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import (
    String, Integer, DateTime, ForeignKey, UniqueConstraint, Index
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base

class Movie(Base):
    __tablename__ = "movies"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    duration_min: Mapped[int] = mapped_column(Integer, nullable=False)
    price_cents: Mapped[int] = mapped_column(Integer, nullable=False, default=1000)
    rating: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)

    shows: Mapped[list["Show"]] = relationship(back_populates="movie", cascade="all, delete-orphan")

class Theater(Base):
    __tablename__ = "theaters"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    city: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    halls: Mapped[list["Hall"]] = relationship(back_populates="theater", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("name", "city", name="uq_theater_name_city"),
    )

class Hall(Base):
    __tablename__ = "halls"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    theater_id: Mapped[int] = mapped_column(ForeignKey("theaters.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)

    theater: Mapped["Theater"] = relationship(back_populates="halls")
    rows: Mapped[list["SeatRow"]] = relationship(back_populates="hall", cascade="all, delete-orphan")
    shows: Mapped[list["Show"]] = relationship(back_populates="hall", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("theater_id", "name", name="uq_hall_theater_name"),
    )

class SeatRow(Base):
    __tablename__ = "seat_rows"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    hall_id: Mapped[int] = mapped_column(ForeignKey("halls.id", ondelete="CASCADE"), nullable=False, index=True)
    row_number: Mapped[int] = mapped_column(Integer, nullable=False)
    seats_in_row: Mapped[int] = mapped_column(Integer, nullable=False)

    hall: Mapped["Hall"] = relationship(back_populates="rows")

    __table_args__ = (
        UniqueConstraint("hall_id", "row_number", name="uq_row_per_hall"),
        Index("ix_seat_rows_hall_row", "hall_id", "row_number"),
    )

class Show(Base):
    __tablename__ = "shows"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id", ondelete="CASCADE"), nullable=False, index=True)
    hall_id: Mapped[int] = mapped_column(ForeignKey("halls.id", ondelete="CASCADE"), nullable=False, index=True)
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, index=True)
    price_cents: Mapped[int] = mapped_column(Integer, nullable=False)

    movie: Mapped["Movie"] = relationship(back_populates="shows")
    hall: Mapped["Hall"] = relationship(back_populates="shows")
    bookings: Mapped[list["Booking"]] = relationship(back_populates="show", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_show_hall_time", "hall_id", "start_time"),
    )

    @property
    def end_time(self) -> datetime:
        return self.start_time + timedelta(minutes=self.movie.duration_min)

class Booking(Base):
    __tablename__ = "bookings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    show_id: Mapped[int] = mapped_column(ForeignKey("shows.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), default=datetime.utcnow, index=True)
    num_seats: Mapped[int] = mapped_column(Integer, nullable=False)
    total_price_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="CONFIRMED")

    show: Mapped["Show"] = relationship(back_populates="bookings")
    seats: Mapped[list["BookingSeat"]] = relationship(back_populates="booking", cascade="all, delete-orphan")

class BookingSeat(Base):
    __tablename__ = "booking_seats"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False)
    row_id: Mapped[int] = mapped_column(ForeignKey("seat_rows.id", ondelete="CASCADE"), nullable=False, index=True)
    seat_number: Mapped[int] = mapped_column(Integer, nullable=False)

    booking: Mapped["Booking"] = relationship(back_populates="seats")

    __table_args__ = (
        Index("ix_booking_seat_row_seat", "row_id", "seat_number"),
    )
