import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

# Check if we're using SQLite for tests
USE_SQLITE_FOR_TESTS = os.environ.get("USE_SQLITE_FOR_TESTS", "").lower() == "true"

if USE_SQLITE_FOR_TESTS:
    # Use SQLite in-memory database for testing
    DATABASE_URL = "sqlite:///:memory:"
    # Create database engine with SQLite-specific settings
    engine = create_engine(
        DATABASE_URL,
        # SQLite-specific connect args
        connect_args={"check_same_thread": False}
    )
else:
    # Get database URL from environment if available (for testing with Supabase)
    DATABASE_URL = os.getenv("DATABASE_URL", str(settings.DATABASE_URL))
    # Create database engine with optimized connection settings for PostgreSQL
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=3600,
        connect_args={"connect_timeout": 10}
    )

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create declarative base for models
Base = declarative_base()

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db():
    """
    Dependency for database session.
    Yields a database session and ensures it is closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()