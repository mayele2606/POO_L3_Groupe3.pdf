from sqlalchemy import Column, Integer, String, Float, Boolean, Date, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import date
from .database import Base
import json

class Room(Base):
    __tablename__ = "rooms"
    
    id = Column(Integer, primary_key=True, index=True)
    number = Column(String, unique=True, nullable=False)
    type = Column(String, nullable=False)  # Single, Double, Suite
    price_per_night = Column(Float, nullable=False)
    capacity = Column(Integer, nullable=False)
    description = Column(String)
    is_active = Column(Boolean, default=True)
    
    reservations = relationship("Reservation", back_populates="room")
    
    def __str__(self):
        return f"Room {self.number} - {self.type} (${self.price_per_night}/night)"
    
    def __repr__(self):
        return f"<Room(id={self.id}, number='{self.number}', type='{self.type}')>"
    
    def to_dict(self):
        return {
            'id': self.id,
            'number': self.number,
            'type': self.type,
            'price_per_night': self.price_per_night,
            'capacity': self.capacity,
            'description': self.description,
            'is_active': self.is_active
        }

class Client(Base):
    __tablename__ = "clients"
    
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    phone = Column(String)
    address = Column(String)
    
    reservations = relationship("Reservation", back_populates="client")
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"
    
    def __repr__(self):
        return f"<Client(id={self.id}, name='{self.first_name} {self.last_name}')>"
    
    def to_dict(self):
        return {
            'id': self.id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'email': self.email,
            'phone': self.phone,
            'address': self.address
        }

class Reservation(Base):
    __tablename__ = "reservations"
    
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    check_in = Column(Date, nullable=False)
    check_out = Column(Date, nullable=False)
    total_price = Column(Float)
    status = Column(String, default="confirmed")  # confirmed, cancelled, completed
    
    room = relationship("Room", back_populates="reservations")
    client = relationship("Client", back_populates="reservations")
    
    __table_args__ = (
        UniqueConstraint('room_id', 'check_in', 'check_out', name='unique_reservation'),
    )
    
    def __str__(self):
        return f"Reservation for {self.client} in {self.room} from {self.check_in} to {self.check_out}"
    
    def __repr__(self):
        return f"<Reservation(id={self.id}, room={self.room_id}, client={self.client_id})>"
    
    def calculate_total_price(self):
        nights = (self.check_out - self.check_in).days
        return nights * self.room.price_per_night
    
    def to_dict(self):
        return {
            'id': self.id,
            'room_id': self.room_id,
            'client_id': self.client_id,
            'check_in': self.check_in.isoformat(),
            'check_out': self.check_out.isoformat(),
            'total_price': self.total_price,
            'status': self.status
        }
    
    @staticmethod
    def check_availability(room_id, check_in, check_out, db):
        """Vérifier si une chambre est disponible pour une période donnée"""
        from sqlalchemy import and_
        
        conflicts = db.query(Reservation).filter(
            Reservation.room_id == room_id,
            Reservation.status == "confirmed",
            and_(
                Reservation.check_in < check_out,
                Reservation.check_out > check_in
            )
        ).first()
        
        return conflicts is None