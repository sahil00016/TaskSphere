import pytest
from uuid import uuid4

from app.db.models.user import User
from app.core.security import verify_password, get_password_hash


def test_user_creation(db, test_org):
    """
    Test creating a new user.
    """
    # Create a user
    user = User(
        email="test@example.com",
        name="Test User",
        password_hash=get_password_hash("password"),
        org_id=test_org.id
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Check that the user was created
    assert user.id is not None
    assert user.email == "test@example.com"
    assert user.name == "Test User"
    assert user.org_id == test_org.id
    
    # Check password hashing
    assert verify_password("password", user.password_hash)
    assert not verify_password("wrong_password", user.password_hash)


def test_user_relationship_with_organization(db, test_user):
    """
    Test user relationship with organization.
    """
    # Get the user from the database
    user = db.query(User).filter(User.id == test_user.id).first()
    
    # Check that the user has an organization
    assert user.organization is not None
    assert user.organization.id == test_user.org_id
    assert user.organization.name == "Test Organization"


def test_user_unique_email_constraint(db, test_user):
    """
    Test that users must have unique emails.
    """
    # Try to create another user with the same email
    duplicate_user = User(
        email=test_user.email,
        name="Another User",
        password_hash=get_password_hash("password"),
        org_id=test_user.org_id
    )
    db.add(duplicate_user)
    
    # Should raise an integrity error
    with pytest.raises(Exception):
        db.commit()
    
    # Rollback the transaction
    db.rollback()


def test_user_password_hashing():
    """
    Test password hashing.
    """
    password = "secure_password"
    hashed_password = get_password_hash(password)
    
    # Hashed password should not be the same as the original
    assert password != hashed_password
    
    # Should verify correctly
    assert verify_password(password, hashed_password)
    assert not verify_password("wrong_password", hashed_password)
    
    # Different passwords should hash to different values
    another_hash = get_password_hash(password)
    assert hashed_password != another_hash  # Bcrypt uses a random salt