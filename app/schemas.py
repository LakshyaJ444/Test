from __future__ import annotations
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

class MovieBase(BaseModel):
    title: str
    duration_min: int
    price_cents: int = 1000
    rating: Optional[str] = None

class MovieCreate(MovieBase):
    pass

class MovieUpdate(BaseModel):
    title: Optional[str] = None
    duration_min: Optional[int] = None
    price_cents: Optional[int] = None
    rating: Optional[str] = None

class MovieOut(MovieBase):
    id: int
    class Config:
        from_attributes = True

class TheaterBase(BaseModel):
    name: str
    city: Optional[str] = None
    address: Optional[str] = None

class TheaterCreate(TheaterBase):
    pass

class TheaterUpdate(BaseModel):
    name: Optional[str] = None
    city: Optional[str] = None
    address: Optional[str] = None

class TheaterOut(TheaterBase):
    id: int
    class Config:
        from_attributes = True

class SeatRowCreate(BaseModel):
    row_number: int
    seats_in_row: int = Field(ge=6)

class HallCreate(BaseModel):
    theater_id: int
    name: str
    rows: List[SeatRowCreate]

class HallUpdate(BaseModel):
    name: Optional[str] = None
    rows: Optional[List[SeatRowCreate]] = None

class SeatRowOut(BaseModel):
    id: int
    row_number: int
    seats_in_row: int
    class Config:
        from_attributes = True

class HallOut(BaseModel):
    id: int
    theater_id: int
    name: str
    rows: List[SeatRowOut]
    class Config:
        from_attributes = True

class ShowCreate(BaseModel):
    movie_id: int
    hall_id: int
    start_time: datetime
    price_cents: Optional[int] = None

class ShowOut(BaseModel):
    id: int
    movie_id: int
    hall_id: int
    start_time: datetime
    price_cents: int
    class Config:
        from_attributes = True

class RowAvailability(BaseModel):
    row_id: int
    row_number: int
    seats_in_row: int
    booked: List[int]
    empty: List[int]
    aisle_seats: List[int]

class ShowAvailabilityOut(BaseModel):
    show_id: int
    hall_id: int
    rows: List[RowAvailability]

class BookingRequest(BaseModel):
    show_id: int
    group_size: int = Field(ge=1)
    preferred_row_number: Optional[int] = None

class BookingSeatOut(BaseModel):
    row_id: int
    row_number: int
    seat_numbers: List[int]

class BookingOut(BaseModel):
    booking_id: int
    show_id: int
    num_seats: int
    total_price_cents: int
    seats: List[BookingSeatOut]

class SuggestionRequest(BaseModel):
    show_id: int
    group_size: int = Field(ge=1)
    limit: int = 5

class SuggestionShow(BaseModel):
    show_id: int
    movie_id: int
    hall_id: int
    start_time: datetime
    price_cents: int

class SuggestionOut(BaseModel):
    requested_show_id: int
    alternatives: List[SuggestionShow]

class AnalyticsQuery(BaseModel):
    movie_id: int
    start: datetime
    end: datetime

class AnalyticsOut(BaseModel):
    movie_id: int
    total_tickets: int
    gmv_cents: int
