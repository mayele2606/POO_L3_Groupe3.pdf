import pytest
from datetime import date, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import Room, Client, Reservation

# Base de données de test (fichier situé à côté de ce module)
from pathlib import Path
BASE_DIR = Path(__file__).parent
SQLALCHEMY_DATABASE_URL = f"sqlite:///{BASE_DIR / 'test.db'}"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

def test_create_room(db_session):
    room = Room(
        number="101",
        type="Double",
        price_per_night=150.0,
        capacity=2,
        description="Belle chambre avec vue"
    )
    db_session.add(room)
    db_session.commit()
    
    assert room.id is not None
    assert str(room) == "Room 101 - Double ($150.0/night)"
    assert repr(room) == f"<Room(id={room.id}, number='101', type='Double')>"

def test_create_client(db_session):
    client = Client(
        first_name="Jean",
        last_name="Dupont",
        email="jean.dupont@email.com",
        phone="0123456789",
        address="123 Rue de Paris"
    )
    db_session.add(client)
    db_session.commit()
    
    assert client.id is not None
    assert str(client) == "Jean Dupont (jean.dupont@email.com)"

def test_reservation_conflict(db_session):
    # Créer une chambre
    room = Room(number="101", type="Double", price_per_night=150.0, capacity=2)
    db_session.add(room)
    db_session.commit()
    
    # Créer un client
    client = Client(first_name="Jean", last_name="Dupont", email="jean@email.com")
    db_session.add(client)
    db_session.commit()
    
    # Première réservation
    reservation1 = Reservation(
        room_id=room.id,
        client_id=client.id,
        check_in=date(2024, 6, 1),
        check_out=date(2024, 6, 5)
    )
    reservation1.total_price = reservation1.calculate_total_price()
    db_session.add(reservation1)
    db_session.commit()
    
    # Vérifier la disponibilité
    is_available = Reservation.check_availability(
        room.id, date(2024, 6, 3), date(2024, 6, 7), db_session
    )
    assert is_available is False
    
    is_available = Reservation.check_availability(
        room.id, date(2024, 6, 5), date(2024, 6, 7), db_session
    )
    assert is_available is True

def test_calculate_total_price(db_session):
    room = Room(number="101", type="Double", price_per_night=150.0, capacity=2)
    db_session.add(room)
    db_session.commit()
    
    client = Client(first_name="Jean", last_name="Dupont", email="jean@email.com")
    db_session.add(client)
    db_session.commit()
    
    reservation = Reservation(
        room_id=room.id,
        client_id=client.id,
        check_in=date(2024, 6, 1),
        check_out=date(2024, 6, 5)
    )
    reservation.room = room
    
    total = reservation.calculate_total_price()
    assert total == 600.0  # 4 nuits * 150€