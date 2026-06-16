from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Date
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    bookings = relationship("Booking", back_populates="user")


class Train(Base):
    __tablename__ = "trains"

    id = Column(Integer, primary_key=True, index=True)
    train_name = Column(String(150), nullable=False)
    train_number = Column(String(20), unique=True, nullable=False)
    source = Column(String(100), nullable=False)
    destination = Column(String(100), nullable=False)
    departure_time = Column(String(10), nullable=False)
    arrival_time = Column(String(10), nullable=False)
    total_seats = Column(Integer, nullable=False, default=72)
    available_seats = Column(Integer, nullable=False, default=72)
    fare = Column(Integer, nullable=False, default=500)

    bookings = relationship("Booking", back_populates="train")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    train_id = Column(Integer, ForeignKey("trains.id"), nullable=False)
    pnr = Column(String(20), unique=True, nullable=False)
    booking_date = Column(DateTime, default=datetime.utcnow)
    travel_date = Column(String(20), nullable=False)
    status = Column(String(20), default="Confirmed")
    total_fare = Column(Integer, default=0)

    user = relationship("User", back_populates="bookings")
    train = relationship("Train", back_populates="bookings")
    passengers = relationship("Passenger", back_populates="booking", cascade="all, delete-orphan")


class Passenger(Base):
    __tablename__ = "passengers"

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=False)
    name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    seat_number = Column(String(10), nullable=False)
    coach = Column(String(10), nullable=False, default="S1")
    status = Column(String(20), default="Confirmed")

    booking = relationship("Booking", back_populates="passengers")
