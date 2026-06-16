from sqlalchemy.orm import Session
from models import Train, Booking, Passenger
from datetime import datetime
import random
import string


def generate_pnr() -> str:
    """Generate PNR in format: TR + timestamp digits + random digits"""
    timestamp_part = datetime.now().strftime("%m%d%H%M")
    random_part = ''.join(random.choices(string.digits, k=4))
    return f"TR{timestamp_part}{random_part}"


def get_booked_seats(db: Session, train_id: int) -> list:
    """Get all booked seat numbers for a train"""
    booked = db.query(Passenger.seat_number).join(Booking).filter(
        Booking.train_id == train_id,
        Booking.status == "Confirmed",
        Passenger.status == "Confirmed"
    ).all()
    return [s[0] for s in booked]


def generate_seat_map(train_id: int, total_seats: int, booked_seats: list) -> list:
    """Generate full seat map with availability status"""
    seats = []
    coaches = ["S1", "S2", "S3"]
    seats_per_coach = total_seats // len(coaches)

    for coach_idx, coach in enumerate(coaches):
        for seat_num in range(1, seats_per_coach + 1):
            seat_id = f"{coach}-{seat_num}"
            seats.append({
                "seat_number": seat_id,
                "coach": coach,
                "is_available": seat_id not in booked_seats
            })

    return seats


def allocate_seats(db: Session, train_id: int, count: int, selected_seats: list = None) -> list:
    """Allocate seats - either selected or next available"""
    booked = get_booked_seats(db, train_id)
    train = db.query(Train).filter(Train.id == train_id).first()

    if selected_seats:
        # Validate selected seats are available
        for seat in selected_seats:
            if seat in booked:
                raise ValueError(f"Seat {seat} is already booked")
        return selected_seats

    # Auto-allocate next available seats
    all_seats = generate_seat_map(train_id, train.total_seats, booked)
    available = [s["seat_number"] for s in all_seats if s["is_available"]]

    if len(available) < count:
        raise ValueError(f"Only {len(available)} seats available, requested {count}")

    return available[:count]


def process_booking(db: Session, user_id: int, train_id: int, travel_date: str,
                    passengers: list, selected_seats: list = None) -> Booking:
    """Process a complete booking"""
    train = db.query(Train).filter(Train.id == train_id).first()
    if not train:
        raise ValueError("Train not found")

    passenger_count = len(passengers)
    if train.available_seats < passenger_count:
        raise ValueError(f"Only {train.available_seats} seats available")

    # Allocate seats
    seats = allocate_seats(db, train_id, passenger_count, selected_seats)

    # Create booking
    pnr = generate_pnr()
    booking = Booking(
        user_id=user_id,
        train_id=train_id,
        pnr=pnr,
        travel_date=travel_date,
        status="Confirmed",
        total_fare=train.fare * passenger_count
    )
    db.add(booking)
    db.flush()

    # Create passengers
    for i, p in enumerate(passengers):
        seat_parts = seats[i].split("-")
        passenger = Passenger(
            booking_id=booking.id,
            name=p.name,
            age=p.age,
            seat_number=seats[i],
            coach=seat_parts[0],
            status="Confirmed"
        )
        db.add(passenger)

    # Update available seats
    train.available_seats -= passenger_count
    db.commit()
    db.refresh(booking)

    return booking


def cancel_booking(db: Session, booking_id: int, passenger_ids: list = None):
    """Cancel full booking or specific passengers"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise ValueError("Booking not found")

    if booking.status == "Cancelled":
        raise ValueError("Booking is already cancelled")

    train = db.query(Train).filter(Train.id == booking.train_id).first()

    if passenger_ids is None:
        # Full cancellation
        for p in booking.passengers:
            if p.status == "Confirmed":
                p.status = "Cancelled"
                train.available_seats += 1
        booking.status = "Cancelled"
    else:
        # Partial cancellation
        cancelled_count = 0
        for p in booking.passengers:
            if p.id in passenger_ids and p.status == "Confirmed":
                p.status = "Cancelled"
                train.available_seats += 1
                cancelled_count += 1

        # Check if all passengers are cancelled
        active = [p for p in booking.passengers if p.status == "Confirmed"]
        if len(active) == 0:
            booking.status = "Cancelled"
        else:
            booking.status = "Partially Cancelled"
            booking.total_fare = train.fare * len(active)

    db.commit()
    db.refresh(booking)
    return booking
