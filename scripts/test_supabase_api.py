"""
Testing Supabase REST API connection (instead of direct PostgreSQL)

This is an alternative approach that uses Supabase's REST API
instead of trying to connect directly to PostgreSQL.
"""

import requests
import json
import sys

# Supabase project details
SUPABASE_URL = "https://ymuipfjtursvzmwyyscx.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InltdWlwZmp0dXJzdnptd3l5c2N4Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTk4MTY5NTcsImV4cCI6MjA3NTM5Mjk1N30.KIM_RQa8X8PRjjHXlAMPNqeqdPcPcJA12ZpnWQ0ckdM"

def test_api_connection():
    """Test connection to Supabase using the REST API."""
    if not SUPABASE_ANON_KEY:
        print("ERROR: You need to set the SUPABASE_ANON_KEY value.")
        print("Get this from your Supabase dashboard under Project Settings > API")
        print("It should look like: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ...")
        return False
        
    print(f"Testing connection to Supabase API: {SUPABASE_URL}")
    
    # Create headers with the anon key
    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Content-Type": "application/json"
    }
    
    try:
        # Try a basic health check
        response = requests.get(
            f"{SUPABASE_URL}/rest/v1/", 
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            print("API connection successful!")
            print(f"Status code: {response.status_code}")
            return True
        else:
            print(f"API connection failed. Status code: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.RequestException as e:
        print(f"API connection error: {e}")
        return False

def print_setup_instructions():
    """Print instructions for setting up the API connection."""
    print("\n===================================")
    print("Supabase API Setup Instructions:")
    print("===================================")
    print("1. Go to your Supabase dashboard: https://app.supabase.com/")
    print(f"2. Select your project: ymuipfjtursvzmwyyscx")
    print("3. Go to Project Settings > API")
    print("4. Copy the 'anon' public API key")
    print("5. Update this script with the key")
    print("\nAlternatively, use the database connection:")
    print("1. Go to Project Settings > Database")
    print("2. Add your IP address to the 'IP Allow List'")
    print("3. Use the 'Connection string' format shown in the dashboard")

if __name__ == "__main__":
    print_setup_instructions()
    if SUPABASE_ANON_KEY:
        success = test_api_connection()
        if not success:
            sys.exit(1)
    else:
        print("\nSkipping API test because SUPABASE_ANON_KEY is not set.")
        sys.exit(1)