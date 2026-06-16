from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime


# ── Auth Schemas ──
class UserRegister(BaseModel):
    name: str
    email: str
    password: str


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ── Train Schemas ──
class TrainResponse(BaseModel):
    id: int
    train_name: str
    train_number: str
    source: str
    destination: str
    departure_time: str
    arrival_time: str
    total_seats: int
    available_seats: int
    fare: int

    class Config:
        from_attributes = True


class TrainSearchRequest(BaseModel):
    source: str
    destination: str
    date: Optional[str] = None


# ── Passenger Schemas ──
class PassengerInput(BaseModel):
    name: str
    age: int


class PassengerResponse(BaseModel):
    id: int
    name: str
    age: int
    seat_number: str
    coach: str
    status: str

    class Config:
        from_attributes = True


# ── Booking Schemas ──
class BookingRequest(BaseModel):
    train_id: int
    travel_date: str
    passengers: List[PassengerInput]
    selected_seats: Optional[List[str]] = None


class BookingResponse(BaseModel):
    id: int
    pnr: str
    booking_date: datetime
    travel_date: str
    status: str
    total_fare: int
    train: TrainResponse
    passengers: List[PassengerResponse]

    class Config:
        from_attributes = True


class CancelRequest(BaseModel):
    booking_id: int
    passenger_ids: Optional[List[int]] = None  # None = full cancel


# ── Seat Schemas ──
class SeatInfo(BaseModel):
    seat_number: str
    coach: str
    is_available: bool


class SeatAvailabilityResponse(BaseModel):
    train_id: int
    train_name: str
    total_seats: int
    available_seats: int
    seats: List[SeatInfo]


# ── Admin Schemas ──
class AdminStats(BaseModel):
    total_users: int
    total_trains: int
    total_bookings: int
    confirmed_bookings: int
    cancelled_bookings: int
