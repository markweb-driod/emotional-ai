"""Standalone Demo Data Seeder CLI.
Usage:
    python backend/seed_demo_data.py          # Seeds demo data if not already present
    python backend/seed_demo_data.py --reset  # Clears existing DB and recreates fresh demo dataset
"""

import sys
import os
from pathlib import Path

# Add backend and root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "backend"))
sys.path.insert(0, str(BASE_DIR))

from app.db.base import Base
from app.db.session import engine, SessionLocal
from app.db.seed_data import seed_database


def main():
    reset_mode = "--reset" in sys.argv

    if reset_mode:
        print("[!] --reset specified. Dropping existing tables and rebuilding schema...")
        Base.metadata.drop_all(bind=engine)

    print("[*] Ensuring database tables exist...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        print("[*] Running database seeding...")
        seed_database(db, force_demo_data=reset_mode)
        print("[+] SUCCESS: Demo data successfully populated in emotional_ai.db!")
    finally:
        db.close()


if __name__ == "__main__":
    main()
