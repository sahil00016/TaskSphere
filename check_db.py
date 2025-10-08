import logging
from app.db.session import get_db

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Try to get a database connection
if __name__ == "__main__":
    print("Trying to connect to database...")
    try:
        db = next(get_db())
        print("Database connection successful!")
    except Exception as e:
        print(f"Database connection failed: {e}")