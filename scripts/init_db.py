"""
Database initialization script for Supabase.
This script creates all required tables in the Supabase database.
"""

import os
import sys
import time

# Add the project root to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
from app.core.config import settings
from app.db.session import Base

def init_db():
    """Initialize the database by creating all tables."""
    # Get database URL from environment or settings
    database_url = os.getenv("DATABASE_URL", str(settings.DATABASE_URL))
    print(f"Connecting to database: {database_url}")
    
    # Create engine with connection pooling settings
    engine = create_engine(
        database_url,
        pool_pre_ping=True,
        pool_recycle=3600,
        connect_args={"connect_timeout": 15}
    )
    
    # Test connection with retries
    connected = False
    max_retries = 5
    for attempt in range(max_retries):
        try:
            print(f"Connection attempt {attempt + 1}/{max_retries}...")
            with engine.connect() as connection:
                result = connection.execute(text("SELECT 1"))
                print(f"Connection successful! Test query result: {result.scalar()}")
                connected = True
                break
        except OperationalError as e:
            print(f"Connection attempt failed: {e}")
            if attempt < max_retries - 1:
                wait_time = 2 * (attempt + 1)
                print(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                print("All connection attempts failed.")
                raise
    
    if connected:
        # Create all tables
        print("Creating tables...")
        Base.metadata.create_all(bind=engine)
        print("Database initialization complete!")

if __name__ == "__main__":
    init_db()