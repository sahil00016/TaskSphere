"""
Test basic connectivity using psycopg2 directly
"""

import psycopg2
import socket

# Set timeout for the socket operations to prevent long hangs
socket.setdefaulttimeout(10)

# Connection parameters
host = "ymuipfjtursvzmwyyscx.supabase.co"
database = "postgres"
user = "postgres"
password = "TaskSphere016"
port = 5432

print(f"Testing connection to: {host}:{port}")
print(f"Database: {database}")
print(f"User: {user}")

try:
    # Attempt the connection
    conn = psycopg2.connect(
        host=host,
        database=database,
        user=user,
        password=password,
        port=port,
        connect_timeout=10
    )
    
    print("Connection established successfully!")
    
    # Test a simple query
    cursor = conn.cursor()
    cursor.execute("SELECT 1 as test")
    result = cursor.fetchone()
    print(f"Test query result: {result[0]}")
    
    # Close connection
    cursor.close()
    conn.close()
    
except psycopg2.OperationalError as e:
    print(f"Connection failed with OperationalError: {e}")
    print("\nPossible solutions:")
    print("1. Check if your IP address is allowed in the Supabase dashboard")
    print("2. Verify PostgreSQL connections are enabled in Supabase project settings")
    print("3. Check if the password is correct")
    
except Exception as e:
    print(f"Connection failed with unexpected error: {e}")

print("\nConnection test complete.")