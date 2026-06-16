from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import User, Train, Booking
from schemas import AdminStats

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats", response_model=AdminStats)
def get_admin_stats(db: Session = Depends(get_db)):
    total_users = db.query(User).count()
    total_trains = db.query(Train).count()
    total_bookings = db.query(Booking).count()
    confirmed = db.query(Booking).filter(Booking.status == "Confirmed").count()
    cancelled = db.query(Booking).filter(Booking.status.in_(["Cancelled", "Partially Cancelled"])).count()

    return AdminStats(
        total_users=total_users,
        total_trains=total_trains,
        total_bookings=total_bookings,
        confirmed_bookings=confirmed,
        cancelled_bookings=cancelled
    )
