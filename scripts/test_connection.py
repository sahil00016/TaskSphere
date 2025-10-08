"""
Test connection to Supabase database.
"""

import os
import sys
from sqlalchemy import create_engine, text
import urllib.parse

# Add the project root to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

def test_connection():
    """Test the connection to the database."""
    # Get the database URL from environment or use a default
    password = urllib.parse.quote_plus("TaskSphere016")
    default_url = f"postgresql://postgres:{password}@ymuipfjtursvzmwyyscx.supabase.co:5432/postgres?connect_timeout=10"
    database_url = os.getenv("DATABASE_URL", default_url)
    
    print(f"Testing connection to: {database_url}")
    
    try:
        # Create engine with timeout settings
        engine = create_engine(
            database_url,
            connect_args={
                "connect_timeout": 10,  # 10 seconds
            },
            pool_pre_ping=True,
            pool_recycle=3600,
            echo=True  # Show SQL for debugging
        )
        
        # Test the connection with a simple query
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print("Connection successful!")
            print(f"Query result: {result.scalar()}")
            
            # Test schema existence
            result = connection.execute(text("SELECT schema_name FROM information_schema.schemata"))
            print("Available schemas:")
            for row in result:
                print(f"  - {row[0]}")
            
            # Test for existing tables
            result = connection.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """))
            tables = [row[0] for row in result]
            
            if tables:
                print("\nExisting tables:")
                for table in tables:
                    print(f"  - {table}")
            else:
                print("\nNo tables found in public schema. Database needs initialization.")
            
    except Exception as e:
        print(f"Connection failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = test_connection()
    if not success:
        print("\nPlease check your environment variables and network connectivity.")
        print("Run setup_supabase.bat to configure the connection correctly.")
    sys.exit(0 if success else 1)