#!/usr/bin/env python3
"""Simple test script to verify project setup."""

import os
import sys
import importlib

def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")
    
    try:
        import fastapi
        print("✅ FastAPI imported successfully")
    except ImportError as e:
        print(f"❌ FastAPI import failed: {e}")
        return False
    
    try:
        import streamlit
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        import google.generativeai
        print("✅ Google Generative AI imported successfully")
    except ImportError as e:
        print(f"❌ Google Generative AI import failed: {e}")
        return False
    
    try:
        import sqlalchemy
        print("✅ SQLAlchemy imported successfully")
    except ImportError as e:
        print(f"❌ SQLAlchemy import failed: {e}")
        return False
    
    try:
        import alembic
        print("✅ Alembic imported successfully")
    except ImportError as e:
        print(f"❌ Alembic import failed: {e}")
        return False
    
    return True


def test_project_modules():
    """Test that project modules can be imported."""
    print("\nTesting project modules...")
    
    # Add src to path
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
    
    try:
        from config import settings
        print("✅ Config module imported successfully")
    except ImportError as e:
        print(f"❌ Config module import failed: {e}")
        return False
    
    try:
        from db import get_db, init_db
        print("✅ Database module imported successfully")
    except ImportError as e:
        print(f"❌ Database module import failed: {e}")
        return False
    
    try:
        from models import Turn, Annotation
        print("✅ Models module imported successfully")
    except ImportError as e:
        print(f"❌ Models module import failed: {e}")
        return False
    
    try:
        from schemas import TurnCreate, AnnotationCreate
        print("✅ Schemas module imported successfully")
    except ImportError as e:
        print(f"❌ Schemas module import failed: {e}")
        return False
    
    return True


def test_file_structure():
    """Test that required files exist."""
    print("\nTesting file structure...")
    
    required_files = [
        'requirements.txt',
        'Makefile',
        'Dockerfile',
        'alembic.ini',
        'src/app.py',
        'src/config.py',
        'src/db.py',
        'src/models.py',
        'src/schemas.py',
        'src/crud.py',
        'ui/app.py',
        'data/seeds/tiny_transcripts.csv'
    ]
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path} exists")
        else:
            print(f"❌ {file_path} missing")
            return False
    
    return True


def test_environment():
    """Test environment configuration."""
    print("\nTesting environment...")
    
    # Check if .env file exists
    if os.path.exists('.env'):
        print("✅ .env file exists")
    else:
        print("⚠️  .env file not found (copy from env.example)")
    
    # Check if logs directory exists
    if os.path.exists('logs'):
        print("✅ logs directory exists")
    else:
        print("⚠️  logs directory not found (will be created automatically)")
    
    return True


def main():
    """Run all tests."""
    print("🧪 Tutor Transcript Annotator - Setup Test")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_project_modules,
        test_file_structure,
        test_environment
    ]
    
    all_passed = True
    for test in tests:
        if not test():
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All tests passed! Project setup looks good.")
        print("\nNext steps:")
        print("1. Copy env.example to .env and add your GOOGLE_API_KEY")
        print("2. Run: make db")
        print("3. Run: make seed")
        print("4. Run: make dev (in one terminal)")
        print("5. Run: make ui (in another terminal)")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
