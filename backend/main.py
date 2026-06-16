from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base, SessionLocal
from models import Train
from routes import auth, trains, booking, pdf, admin

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Railway Reservation System",
    description="Futuristic Railway Reservation System API",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(auth.router)
app.include_router(trains.router)
app.include_router(booking.router)
app.include_router(pdf.router)
app.include_router(admin.router)


@app.on_event("startup")
def seed_data():
    """Seed sample trains into database"""
    db = SessionLocal()
    try:
        existing = db.query(Train).count()
        if existing == 0:
            sample_trains = [
                Train(
                    train_name="Shatabdi Express",
                    train_number="12001",
                    source="Chennai",
                    destination="Coimbatore",
                    departure_time="06:00",
                    arrival_time="13:30",
                    total_seats=72,
                    available_seats=72,
                    fare=850
                ),
                Train(
                    train_name="Brindavan Express",
                    train_number="12639",
                    source="Chennai",
                    destination="Bangalore",
                    departure_time="07:50",
                    arrival_time="14:00",
                    total_seats=72,
                    available_seats=72,
                    fare=650
                ),
                Train(
                    train_name="Vaigai Express",
                    train_number="12635",
                    source="Madurai",
                    destination="Trichy",
                    departure_time="09:15",
                    arrival_time="12:30",
                    total_seats=72,
                    available_seats=72,
                    fare=350
                ),
                Train(
                    train_name="Pallavan Express",
                    train_number="12605",
                    source="Chennai",
                    destination="Madurai",
                    departure_time="15:30",
                    arrival_time="23:45",
                    total_seats=72,
                    available_seats=72,
                    fare=750
                ),
                Train(
                    train_name="Rockfort Express",
                    train_number="12655",
                    source="Chennai",
                    destination="Trichy",
                    departure_time="22:00",
                    arrival_time="05:30",
                    total_seats=72,
                    available_seats=72,
                    fare=550
                ),
                Train(
                    train_name="Kovai Express",
                    train_number="12675",
                    source="Coimbatore",
                    destination="Chennai",
                    departure_time="14:20",
                    arrival_time="21:45",
                    total_seats=72,
                    available_seats=72,
                    fare=800
                ),
            ]
            db.add_all(sample_trains)
            db.commit()
            print("Sample train data seeded successfully!")
    finally:
        db.close()


@app.get("/")
def root():
    return {"message": "Railway Reservation System API", "status": "running"}
