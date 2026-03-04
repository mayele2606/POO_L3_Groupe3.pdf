from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List
from datetime import date
from .. import models, schemas
from ..database import SessionLocal

router = APIRouter(prefix="/availability", tags=["availability"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/check")
def check_availability(check: schemas.AvailabilityCheck, db: Session = Depends(get_db)):
    """Vérifier les chambres disponibles pour une période donnée"""
    
    # Requête de base pour les chambres actives
    query = db.query(models.Room).filter(models.Room.is_active == True)
    
    # Filtrer par type si spécifié
    if check.room_type:
        query = query.filter(models.Room.type == check.room_type)
    
    # Filtrer par capacité si spécifiée
    if check.capacity:
        query = query.filter(models.Room.capacity >= check.capacity)
    
    all_rooms = query.all()
    available_rooms = []
    
    for room in all_rooms:
        if models.Reservation.check_availability(room.id, check.check_in, check.check_out, db):
            available_rooms.append(room)
    
    return {
        "check_in": check.check_in,
        "check_out": check.check_out,
        "available_rooms": [room.to_dict() for room in available_rooms],
        "total_available": len(available_rooms)
    }

@router.get("/rooms/{room_id}")
def check_room_availability(room_id: int, check_in: date, check_out: date, db: Session = Depends(get_db)):
    """Vérifier la disponibilité d'une chambre spécifique"""
    
    room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    is_available = models.Reservation.check_availability(room_id, check_in, check_out, db)
    
    return {
        "room": room.to_dict(),
        "check_in": check_in,
        "check_out": check_out,
        "is_available": is_available
    }