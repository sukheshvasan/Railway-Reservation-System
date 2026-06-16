from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models import Train
from schemas import TrainResponse
from typing import Optional

router = APIRouter(prefix="/trains", tags=["Trains"])


@router.get("", response_model=list[TrainResponse])
def get_all_trains(db: Session = Depends(get_db)):
    trains = db.query(Train).all()
    return trains


@router.get("/search", response_model=list[TrainResponse])
def search_trains(
    source: str = Query(..., description="Source station"),
    destination: str = Query(..., description="Destination station"),
    date: Optional[str] = Query(None, description="Travel date"),
    db: Session = Depends(get_db)
):
    query = db.query(Train).filter(
        Train.source.ilike(f"%{source}%"),
        Train.destination.ilike(f"%{destination}%")
    )
    trains = query.all()
    if not trains:
        raise HTTPException(status_code=404, detail="No trains found for this route")
    return trains


@router.get("/{train_id}", response_model=TrainResponse)
def get_train(train_id: int, db: Session = Depends(get_db)):
    train = db.query(Train).filter(Train.id == train_id).first()
    if not train:
        raise HTTPException(status_code=404, detail="Train not found")
    return train
