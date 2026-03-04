#!/usr/bin/env python3
"""
Script pour créer et initialiser la base de données
"""
import os
import sys
from pathlib import Path

# Add project root to sys.path so that "app" can be imported when executing
# this script directly
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import engine, Base, DATA_DIR
from app.init_db import init_database

# compute the same data directory as the database module (DB lives in
# app/data) to avoid mismatched locations
root_dir = Path(__file__).parent.parent
app_dir = root_dir / "app"

# ensure data directory exists (DATA_DIR already does this when imported,
# but it doesn't hurt to reaffirm)
DATA_DIR.mkdir(exist_ok=True)

def create_database():
    """Créer la base de données et les tables"""
    
    print("=" * 50)
    print("🗄️  CRÉATION DE LA BASE DE DONNÉES")
    print("=" * 50)
    
    # Créer le dossier data s'il n'existe pas
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    
    # Chemin de la base de données
    db_path = data_dir / "hotel.db"
    
    if db_path.exists():
        print(f"⚠️  La base de données existe déjà: {db_path}")
        response = input("Voulez-vous la recréer ? (o/n): ")
        if response.lower() == 'o':
            os.remove(db_path)
            print("✅ Ancienne base de données supprimée")
        else:
            print("❌ Opération annulée")
            return
    
    # Créer les tables
    print("\n📦 Création des tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables créées avec succès")
    
    # Initialiser avec des données
    print("\n📊 Initialisation avec des données d'exemple...")
    init_database()
    
    print("\n" + "=" * 50)
    print("✅ Base de données prête !")
    print(f"📁 Emplacement: {db_path.absolute()}")
    print("=" * 50)

if __name__ == "__main__":
    create_database()