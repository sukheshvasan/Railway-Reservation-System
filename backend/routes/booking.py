from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Booking, Train, User
from schemas import (
    BookingRequest, BookingResponse, CancelRequest,
    SeatAvailabilityResponse, SeatInfo
)
from services.auth_service import get_current_user
from services.booking_service import (
    get_booked_seats, generate_seat_map,
    process_booking, cancel_booking
)

router = APIRouter(tags=["Booking"])


@router.get("/availability/{train_id}", response_model=SeatAvailabilityResponse)
def get_seat_availability(train_id: int, db: Session = Depends(get_db)):
    train = db.query(Train).filter(Train.id == train_id).first()
    if not train:
        raise HTTPException(status_code=404, detail="Train not found")

    booked = get_booked_seats(db, train_id)
    seats = generate_seat_map(train_id, train.total_seats, booked)

    return SeatAvailabilityResponse(
        train_id=train.id,
        train_name=train.train_name,
        total_seats=train.total_seats,
        available_seats=train.available_seats,
        seats=[SeatInfo(**s) for s in seats]
    )


@router.post("/book-ticket", response_model=BookingResponse)
def book_ticket(
    data: BookingRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        booking = process_booking(
            db=db,
            user_id=current_user.id,
            train_id=data.train_id,
            travel_date=data.travel_date,
            passengers=data.passengers,
            selected_seats=data.selected_seats
        )
        return booking
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/cancel-ticket", response_model=BookingResponse)
def cancel_ticket(
    data: CancelRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify booking belongs to user
    booking = db.query(Booking).filter(
        Booking.id == data.booking_id,
        Booking.user_id == current_user.id
    ).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    try:
        updated = cancel_booking(db, data.booking_id, data.passenger_ids)
        return updated
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/booking-history/{user_id}", response_model=list[BookingResponse])
def get_booking_history(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Access denied")

    bookings = db.query(Booking).filter(
        Booking.user_id == user_id
    ).order_by(Booking.booking_date.desc()).all()

    return bookings
