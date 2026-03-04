from pydantic import BaseModel, Field, EmailStr
from datetime import date
from typing import Optional

class RoomBase(BaseModel):
    number: str
    type: str
    price_per_night: float
    capacity: int
    description: Optional[str] = None
    is_active: bool = True

class RoomCreate(RoomBase):
    pass

class Room(RoomBase):
    id: int
    
    class Config:
        from_attributes = True

class ClientBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    address: Optional[str] = None

class ClientCreate(ClientBase):
    pass

class Client(ClientBase):
    id: int
    
    class Config:
        from_attributes = True

class ReservationBase(BaseModel):
    room_id: int
    client_id: int
    check_in: date
    check_out: date
    status: str = "confirmed"

class ReservationCreate(ReservationBase):
    pass

class Reservation(ReservationBase):
    id: int
    total_price: float
    
    class Config:
        from_attributes = True

class AvailabilityCheck(BaseModel):
    check_in: date
    check_out: date
    room_type: Optional[str] = None
    capacity: Optional[int] = None