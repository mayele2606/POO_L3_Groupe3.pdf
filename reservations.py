from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import date
from .. import models, schemas
from ..database import SessionLocal

router = APIRouter(prefix="/reservations", tags=["reservations"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/", response_model=List[schemas.Reservation])
def get_reservations(db: Session = Depends(get_db)):
    return db.query(models.Reservation).all()

@router.get("/{reservation_id}", response_model=schemas.Reservation)
def get_reservation(reservation_id: int, db: Session = Depends(get_db)):
    reservation = db.query(models.Reservation).filter(models.Reservation.id == reservation_id).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return reservation

@router.post("/", response_model=schemas.Reservation)
def create_reservation(reservation: schemas.ReservationCreate, db: Session = Depends(get_db)):
    # Vérifier si la chambre existe
    room = db.query(models.Room).filter(models.Room.id == reservation.room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    # Vérifier si le client existe
    client = db.query(models.Client).filter(models.Client.id == reservation.client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    # Vérifier la disponibilité
    if not models.Reservation.check_availability(reservation.room_id, reservation.check_in, reservation.check_out, db):
        raise HTTPException(status_code=400, detail="Room is not available for the selected dates")
    
    # Créer la réservation
    db_reservation = models.Reservation(**reservation.dict())
    db_reservation.room = room
    db_reservation.total_price = db_reservation.calculate_total_price()
    
    db.add(db_reservation)
    db.commit()
    db.refresh(db_reservation)
    return db_reservation

@router.put("/{reservation_id}", response_model=schemas.Reservation)
def update_reservation(reservation_id: int, reservation: schemas.ReservationCreate, db: Session = Depends(get_db)):
    db_reservation = db.query(models.Reservation).filter(models.Reservation.id == reservation_id).first()
    if not db_reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    
    # Vérifier la disponibilité si les dates changent
    if (reservation.check_in != db_reservation.check_in or 
        reservation.check_out != db_reservation.check_out or 
        reservation.room_id != db_reservation.room_id):
        
        if not models.Reservation.check_availability(reservation.room_id, reservation.check_in, reservation.check_out, db):
            raise HTTPException(status_code=400, detail="Room is not available for the selected dates")
    
    for key, value in reservation.dict().items():
        setattr(db_reservation, key, value)
    
    db_reservation.total_price = db_reservation.calculate_total_price()
    db.commit()
    db.refresh(db_reservation)
    return db_reservation

@router.delete("/{reservation_id}")
def cancel_reservation(reservation_id: int, db: Session = Depends(get_db)):
    db_reservation = db.query(models.Reservation).filter(models.Reservation.id == reservation_id).first()
    if not db_reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    
    db_reservation.status = "cancelled"
    db.commit()
    return {"message": "Reservation cancelled successfully"}