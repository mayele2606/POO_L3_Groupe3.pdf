#!/usr/bin/env python3
"""
Script pour exécuter tous les tests
"""
import pytest
import sys
import os
from pathlib import Path

def run_tests():
    """Exécuter tous les tests"""
    print("🧪 Exécution des tests...\n")
    
    # Ajouter le répertoire courant au PATH
    sys.path.insert(0, str(Path(__file__).parent))
    
    # Arguments pour pytest
    args = [
        "-v",  # Mode verbeux
        "--tb=short",  # Traces courtes
        "--maxfail=1",  # Arrêter après 1 échec
        "tests/"  # Dossier des tests
    ]
    
    # Exécuter les tests
    result = pytest.main(args)
    
    if result == 0:
        print("\n✅ Tous les tests ont réussi !")
    else:
        print(f"\n❌ {result} test(s) ont échoué")
    
    return result

if __name__ == "__main__":
    sys.exit(run_tests())