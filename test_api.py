import pytest
from fastapi.testclient import TestClient
from datetime import date, timedelta
from app.main import app

# create a separate sqlite file next to this test module so running the
# suite doesn't modify the real application database
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB_PATH = Path(__file__).parent / "test_api.db"
TEST_DB_URL = f"sqlite:///{TEST_DB_PATH}"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# patch the imported database module so that API routes use our test engine
import app.database as app_db
app_db.engine = engine
app_db.SessionLocal = TestingSessionLocal

from app.database import Base
from app.models import Room, Client, Reservation

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_database():
    """Configurer la base de données pour les tests"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_create_room():
    """Test de création d'une chambre"""
    response = client.post("/rooms/", json={
        "number": "301",
        "type": "Suite",
        "price_per_night": 200.0,
        "capacity": 3,
        "description": "Suite de luxe",
        "is_active": True
    })
    assert response.status_code == 200
    data = response.json()
    assert data["number"] == "301"
    assert data["type"] == "Suite"
    assert data["price_per_night"] == 200.0

def test_get_rooms():
    """Test de récupération des chambres"""
    # Créer une chambre d'abord
    client.post("/rooms/", json={
        "number": "302",
        "type": "Double",
        "price_per_night": 150.0,
        "capacity": 2
    })
    
    response = client.get("/rooms/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1

def test_create_client():
    """Test de création d'un client"""
    response = client.post("/clients/", json={
        "first_name": "Test",
        "last_name": "User",
        "email": "test.user@email.com",
        "phone": "0123456789",
        "address": "123 Test Street"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["first_name"] == "Test"
    assert data["email"] == "test.user@email.com"

def test_create_reservation():
    """Test de création d'une réservation"""
    # Créer une chambre
    room_response = client.post("/rooms/", json={
        "number": "303",
        "type": "Double",
        "price_per_night": 150.0,
        "capacity": 2
    })
    room = room_response.json()
    
    # Créer un client
    client_response = client.post("/clients/", json={
        "first_name": "Reservation",
        "last_name": "Test",
        "email": "reservation.test@email.com"
    })
    test_client = client_response.json()
    
    # Créer une réservation
    today = date.today()
    check_in = today + timedelta(days=10)
    check_out = today + timedelta(days=15)
    
    response = client.post("/reservations/", json={
        "room_id": room["id"],
        "client_id": test_client["id"],
        "check_in": check_in.isoformat(),
        "check_out": check_out.isoformat()
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["room_id"] == room["id"]
    assert data["client_id"] == test_client["id"]
    assert data["status"] == "confirmed"

def test_reservation_conflict():
    """Test de conflit de réservation"""
    # Créer une chambre
    room_response = client.post("/rooms/", json={
        "number": "304",
        "type": "Single",
        "price_per_night": 80.0,
        "capacity": 1
    })
    room = room_response.json()
    
    # Créer un client
    client_response = client.post("/clients/", json={
        "first_name": "Conflict",
        "last_name": "Test",
        "email": "conflict.test@email.com"
    })
    test_client = client_response.json()
    
    # Dates pour la première réservation
    today = date.today()
    check_in = today + timedelta(days=20)
    check_out = today + timedelta(days=25)
    
    # Première réservation
    response1 = client.post("/reservations/", json={
        "room_id": room["id"],
        "client_id": test_client["id"],
        "check_in": check_in.isoformat(),
        "check_out": check_out.isoformat()
    })
    assert response1.status_code == 200
    
    # Tentative de deuxième réservation (conflit)
    response2 = client.post("/reservations/", json={
        "room_id": room["id"],
        "client_id": test_client["id"],
        "check_in": (check_in + timedelta(days=2)).isoformat(),
        "check_out": (check_out - timedelta(days=2)).isoformat()
    })
    
    assert response2.status_code == 400
    assert "not available" in response2.json()["detail"].lower()

def test_check_availability():
    """Test de vérification de disponibilité"""
    # Créer des chambres
    room1 = client.post("/rooms/", json={
        "number": "305",
        "type": "Single",
        "price_per_night": 80.0,
        "capacity": 1
    }).json()
    
    room2 = client.post("/rooms/", json={
        "number": "306",
        "type": "Double",
        "price_per_night": 120.0,
        "capacity": 2
    }).json()
    
    # Créer un client
    test_client = client.post("/clients/", json={
        "first_name": "Availability",
        "last_name": "Test",
        "email": "availability.test@email.com"
    }).json()
    
    # Réserver une chambre
    today = date.today()
    check_in = today + timedelta(days=30)
    check_out = today + timedelta(days=35)
    
    client.post("/reservations/", json={
        "room_id": room1["id"],
        "client_id": test_client["id"],
        "check_in": check_in.isoformat(),
        "check_out": check_out.isoformat()
    })
    
    # Vérifier la disponibilité
    response = client.post("/availability/check", json={
        "check_in": check_in.isoformat(),
        "check_out": check_out.isoformat()
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["check_in"] == check_in.isoformat()
    assert data["check_out"] == check_out.isoformat()
    
    # Vérifier que la chambre réservée n'est pas disponible
    room_ids = [room["id"] for room in data["available_rooms"]]
    assert room1["id"] not in room_ids
    assert room2["id"] in room_ids

def test_export_rooms():
    """Test d'export des chambres"""
    # Créer quelques chambres
    client.post("/rooms/", json={"number": "401", "type": "Single", "price_per_night": 70.0, "capacity": 1})
    client.post("/rooms/", json={"number": "402", "type": "Double", "price_per_night": 110.0, "capacity": 2})
    
    response = client.get("/rooms/export/json")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2

def test_import_rooms():
    """Test d'import des chambres"""
    rooms_data = [
        {"number": "501", "type": "Single", "price_per_night": 75.0, "capacity": 1},
        {"number": "502", "type": "Double", "price_per_night": 115.0, "capacity": 2}
    ]
    
    response = client.post("/rooms/import/json", json=rooms_data)
    assert response.status_code == 200
    
    # Vérifier que les chambres ont été importées
    get_response = client.get("/rooms/")
    assert len(get_response.json()) >= 2

def test_stats_endpoint():
    """Test de l'endpoint des statistiques"""
    # Créer des données de test
    client.post("/rooms/", json={"number": "601", "type": "Single", "price_per_night": 70.0, "capacity": 1})
    client.post("/clients/", json={"first_name": "Stats", "last_name": "Test", "email": "stats.test@email.com"})
    
    response = client.get("/api/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_rooms" in data
    assert "total_clients" in data
    assert "active_reservations" in data
    assert "total_revenue" in data