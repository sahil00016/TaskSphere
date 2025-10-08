"""
Test Supabase connection with the correct db. prefix
"""

import psycopg2
import socket

# Set timeout for the socket operations to prevent long hangs
socket.setdefaulttimeout(10)

# Connection parameters with the 'db.' prefix
host = "db.ymuipfjtursvzmwyyscx.supabase.co"  # Note the 'db.' prefix!
database = "postgres"
user = "postgres"
password = "TaskSphere016"
port = 5432  # Regular PostgreSQL port
# Alternative pooled connection port: 6543

print(f"Testing connection to: {host}:{port}")
print(f"Database: {database}")
print(f"User: {user}")
print("Attempting connection (timeout: 10 seconds)...")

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