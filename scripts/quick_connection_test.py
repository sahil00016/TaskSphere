"""
Quick test for Supabase connection
"""

import psycopg2
import urllib.parse

# Connection parameters
host = "ymuipfjtursvzmwyyscx.supabase.co"
database = "postgres"
user = "postgres"
password = urllib.parse.quote_plus("TaskSphere016")

# Form connection string
conn_string = f"host={host} dbname={database} user={user} password={password}"

print(f"Connecting to: {host}...")

try:
    # Connect to the database
    connection = psycopg2.connect(conn_string)
    
    # Create a cursor
    cursor = connection.cursor()
    
    # Execute a test query
    cursor.execute("SELECT version();")
    
    # Get the result
    db_version = cursor.fetchone()
    print(f"PostgreSQL version: {db_version[0]}")
    
    # Close the connection
    cursor.close()
    connection.close()
    print("Connection test successful!")

except Exception as e:
    print(f"Connection failed: {e}")

print("Test complete.")