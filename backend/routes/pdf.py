from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from database import get_db
from models import Booking
from services.auth_service import get_current_user
from utils.pdf_generator import generate_ticket_pdf

router = APIRouter(tags=["PDF"])


@router.get("/download-ticket/{booking_id}")
def download_ticket(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    # Prepare booking data for PDF
    booking_data = {
        "id": booking.id,
        "pnr": booking.pnr,
        "booking_date": booking.booking_date.strftime("%Y-%m-%d %H:%M"),
        "travel_date": booking.travel_date,
        "status": booking.status,
        "total_fare": booking.total_fare,
        "train": {
            "train_name": booking.train.train_name,
            "train_number": booking.train.train_number,
            "source": booking.train.source,
            "destination": booking.train.destination,
            "departure_time": booking.train.departure_time,
            "arrival_time": booking.train.arrival_time,
        },
        "passengers": [
            {
                "name": p.name,
                "age": p.age,
                "seat_number": p.seat_number,
                "coach": p.coach,
                "status": p.status,
            }
            for p in booking.passengers
        ],
    }

    pdf_buffer = generate_ticket_pdf(booking_data)

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=ticket_{booking.pnr}.pdf"
        }
    )
