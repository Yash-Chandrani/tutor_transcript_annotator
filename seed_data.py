#!/usr/bin/env python3
"""Seed script to load sample data into the database."""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import pandas as pd
from src.crud import create_turn
from src.services.parsing import parse_csv
from src.db import SessionLocal


def seed_database():
    """Load sample data into the database."""
    print("🌱 Seeding database with sample data...")
    
    try:
        # Read the CSV file
        csv_path = 'data/seeds/tiny_transcripts.csv'
        if not os.path.exists(csv_path):
            print(f"❌ Sample data file not found: {csv_path}")
            return False
        
        # Read CSV content directly
        with open(csv_path, 'r', encoding='utf-8') as f:
            csv_content = f.read()
        
        print(f"📊 Loaded CSV content ({len(csv_content)} characters)")
        print(f"📝 CSV content preview: {csv_content[:200]}...")
        
        turns = parse_csv(csv_content)
        print(f"✅ Parsed {len(turns)} turns")
        
        # Create database session
        db = SessionLocal()
        
        # Insert turns into database
        created_count = 0
        for turn in turns:
            try:
                create_turn(db, turn)
                created_count += 1
            except Exception as e:
                print(f"⚠️  Failed to create turn {turn.turn_id}: {e}")
        
        db.close()
        
        print(f"✅ Successfully created {created_count} turns in database")
        return True
        
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        return False


if __name__ == "__main__":
    success = seed_database()
    sys.exit(0 if success else 1)
