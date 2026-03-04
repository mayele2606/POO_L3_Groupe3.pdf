#!/usr/bin/env python3
"""
Script de démonstration pour le système de réservation
"""
import requests
import json
from datetime import date, timedelta
import sys
from pathlib import Path

# Ajouter le répertoire parent au PATH
sys.path.insert(0, str(Path(__file__).parent.parent))

BASE_URL = "http://localhost:8000"

def demo():
    """Démonstration des fonctionnalités principales"""
    
    print("=" * 50)
    print("🚀 DÉMONSTRATION DU SYSTÈME DE RÉSERVATION")
    print("=" * 50)
    
    # 1. Vérifier que l'API est accessible
    try:
        response = requests.get(f"{BASE_URL}/")
        print("✅ API accessible")
    except:
        print("❌ API non accessible. Démarrez d'abord l'application avec 'python run.py'")
        return
    
    # 2. Créer une nouvelle chambre
    print("\n📌 Création d'une nouvelle chambre...")
    room_data = {
        "number": "701",
        "type": "Suite",
        "price_per_night": 280.0,
        "capacity": 4,
        "description": "Suite présidentielle avec vue panoramique",
        "is_active": True
    }
    response = requests.post(f"{BASE_URL}/rooms/", json=room_data)
    if response.status_code == 200:
        room = response.json()
        print(f"   ✅ Chambre créée: {room}")
    else:
        print(f"   ❌ Erreur: {response.json()}")
        return
    
    # 3. Créer un nouveau client
    print("\n📌 Création d'un nouveau client...")
    client_data = {
        "first_name": "Jean",
        "last_name": "Dupont",
        "email": "jean.dupont@demo.com",
        "phone": "0123456789",
        "address": "123 Rue de la Démo"
    }
    response = requests.post(f"{BASE_URL}/clients/", json=client_data)
    if response.status_code == 200:
        client = response.json()
        print(f"   ✅ Client créé: {client['first_name']} {client['last_name']}")
    else:
        print(f"   ❌ Erreur: {response.json()}")
        return
    
    # 4. Vérifier la disponibilité
    print("\n📌 Vérification de disponibilité...")
    today = date.today()
    check_in = today + timedelta(days=15)
    check_out = today + timedelta(days=20)
    
    availability_data = {
        "check_in": check_in.isoformat(),
        "check_out": check_out.isoformat()
    }
    response = requests.post(f"{BASE_URL}/availability/check", json=availability_data)
    if response.status_code == 200:
        available = response.json()
        print(f"   ✅ {available['total_available']} chambre(s) disponible(s)")
    else:
        print(f"   ❌ Erreur: {response.json()}")
    
    # 5. Créer une réservation
    print("\n📌 Création d'une réservation...")
    reservation_data = {
        "room_id": room["id"],
        "client_id": client["id"],
        "check_in": check_in.isoformat(),
        "check_out": check_out.isoformat()
    }
    response = requests.post(f"{BASE_URL}/reservations/", json=reservation_data)
    if response.status_code == 200:
        reservation = response.json()
        print(f"   ✅ Réservation créée: {reservation}")
    else:
        print(f"   ❌ Erreur: {response.json()}")
    
    # 6. Afficher les statistiques
    print("\n📌 Statistiques actuelles:")
    response = requests.get(f"{BASE_URL}/api/stats")
    if response.status_code == 200:
        stats = response.json()
        print(f"   🏨 Chambres: {stats['total_rooms']}")
        print(f"   👥 Clients: {stats['total_clients']}")
        print(f"   📅 Réservations actives: {stats['active_reservations']}")
        print(f"   💰 Chiffre d'affaires: {stats['total_revenue']} €")
    
    print("\n" + "=" * 50)
    print("✅ Démonstration terminée !")
    print("=" * 50)

if __name__ == "__main__":
    demo()