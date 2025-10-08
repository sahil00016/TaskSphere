"""
Test script for Supabase authentication.
"""
import os
import sys
import json
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Set the USE_SUPABASE environment variable to True
os.environ["USE_SUPABASE"] = "true"

# Add the project root to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.db.auth_adapter import auth
from app.schemas.user import UserCreate, UserUpdate

# Test user creation
def test_user_create():
    """Test creating a user."""
    print("Testing user creation...")
    
    # Create a new user with credentials from env vars
    test_email = os.getenv("TEST_USER_EMAIL", "test@example.com")
    test_password = os.getenv("TEST_USER_PASSWORD")
    if not test_password:
        print("ERROR: TEST_USER_PASSWORD environment variable not set")
        return None
        
    user = UserCreate(
        email=test_email,
        password=test_password,
        name="Test User"
    )
    
    # Create the user in Supabase
    try:
        created_user = auth.create(None, obj_in=user)
        print("User created successfully:")
        print(json.dumps(created_user, indent=2))
        return created_user
    except Exception as e:
        print(f"Error creating user: {e}")
        return None

# Test user authentication
def test_user_authenticate(email, password):
    """Test authenticating a user."""
    print(f"\nTesting user authentication for {email}...")
    
    # Authenticate the user
    try:
        user = auth.authenticate(None, email=email, password=password)
        if user:
            print("Authentication successful:")
            print(json.dumps(user, indent=2))
        else:
            print("Authentication failed: Invalid credentials")
        return user
    except Exception as e:
        print(f"Error authenticating user: {e}")
        return None

# Test user update
def test_user_update(user):
    """Test updating a user."""
    print("\nTesting user update...")
    
    # Update the user
    update_data = UserUpdate(
        name="Updated Test User"
    )
    
    try:
        updated_user = auth.update(None, db_obj=user, obj_in=update_data)
        print("User updated successfully:")
        print(json.dumps(updated_user, indent=2))
        return updated_user
    except Exception as e:
        print(f"Error updating user: {e}")
        return None

# Test getting user by email
def test_get_by_email(email):
    """Test getting a user by email."""
    print(f"\nTesting get user by email for {email}...")
    
    try:
        user = auth.get_by_email(None, email=email)
        if user:
            print("User found:")
            print(json.dumps(user, indent=2))
        else:
            print(f"No user found with email {email}")
        return user
    except Exception as e:
        print(f"Error getting user: {e}")
        return None

# Test getting user by ID
def test_get_by_id(user_id):
    """Test getting a user by ID."""
    print(f"\nTesting get user by ID for {user_id}...")
    
    try:
        user = auth.get(None, id=user_id)
        if user:
            print("User found:")
            print(json.dumps(user, indent=2))
        else:
            print(f"No user found with ID {user_id}")
        return user
    except Exception as e:
        print(f"Error getting user: {e}")
        return None

# Test getting multiple users
def test_get_multi():
    """Test getting multiple users."""
    print("\nTesting get multiple users...")
    
    try:
        users = auth.get_multi(None)
        print(f"Found {len(users)} users:")
        for user in users:
            print(json.dumps(user, indent=2))
        return users
    except Exception as e:
        print(f"Error getting users: {e}")
        return None

# Run tests
if __name__ == "__main__":
    # Create a new user
    new_user = test_user_create()
    
    if new_user:
        # Get user ID
        user_id = new_user.get("id")
        
        # Test authentication
        auth_user = test_user_authenticate("test@example.com", "password123")
        
        # Test invalid authentication
        test_user_authenticate("test@example.com", "wrongpassword")
        
        # Test update
        if auth_user:
            updated_user = test_user_update(auth_user)
        
        # Test get by email
        email_user = test_get_by_email("test@example.com")
        
        # Test get by ID
        if user_id:
            id_user = test_get_by_id(user_id)
        
        # Test get multiple users
        multi_users = test_get_multi()
        
        # Delete the test user
        if user_id:
            print(f"\nDeleting test user with ID {user_id}...")
            try:
                result = auth.remove(None, id=user_id)
                print(f"User deleted: {result}")
            except Exception as e:
                print(f"Error deleting user: {e}")
    else:
        print("Skipping other tests because user creation failed.")