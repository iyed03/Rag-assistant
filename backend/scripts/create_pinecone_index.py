#!/usr/bin/env python
"""
Script pour créer l'index Pinecone.

Usage:
    python scripts/create_pinecone_index.py          # utilise .env
    python scripts/create_pinecone_index.py --force  # recrée si existe (supprime puis crée)

Exécuter depuis la racine du projet backend :
    cd backend
    python scripts/create_pinecone_index.py
"""
import argparse
import sys
from pathlib import Path

# Ajouter le répertoire backend au PYTHONPATH
backend_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_root))


def main():
    parser = argparse.ArgumentParser(description="Créer l'index Pinecone pour le RAG")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Supprimer l'index s'il existe et le recréer",
    )
    args = parser.parse_args()

    # Import direct pour éviter de charger pinecone_store (qui requiert un index existant)
    from app.rag.vector_store import index_manager

    try:
        config = index_manager.get_index_config()
        print(f"Configuration: {config['name']} | dim={config['dimension']} | region={config['region']}")

        if args.force and index_manager.index_exists(config["name"]):
            pc = index_manager.get_pinecone_client()
            pc.delete_index(config["name"])
            print(f"Index '{config['name']}' supprimé.")

        name = index_manager.create_index_if_not_exists()
        print(f"Index '{name}' prêt.")
        return 0
    except ValueError as e:
        print(f"Erreur: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Erreur inattendue: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
