#!/usr/bin/env python3
"""
Script principal pour lancer l'application
"""
import uvicorn
import os
from pathlib import Path

if __name__ == "__main__":
    print("=" * 50)
    print("🏨 SYSTÈME DE RÉSERVATION D'HÔTEL")
    print("=" * 50)
    
    # Créer le dossier data s'il n'existe pas (toujours à l'intérieur de
    # l'application, pas dans le répertoire de travail courant).
    BASE_DIR = Path(__file__).parent
    data_dir = BASE_DIR / "data"
    data_dir.mkdir(exist_ok=True)
    
    # Vérifier si la base de données existe
    db_path = data_dir / "hotel.db"
    if not db_path.exists():
        print("⚠️  Base de données non trouvée.")
        print("📌 Lancez d'abord: python scripts/create_db.py")
        response = input("Voulez-vous la créer maintenant ? (o/n): ")
        if response.lower() == 'o':
            from scripts.create_db import create_database
            create_database()
        else:
            print("❌ Impossible de démarrer sans base de données")
            sys.exit(1)
    
    print("\n🚀 Démarrage du serveur...")
    print("📁 Accès: http://localhost:8000")
    print("📚 Documentation: http://localhost:8000/docs")
    print("=" * 50 + "\n")
    
    # Lancer l'application
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )