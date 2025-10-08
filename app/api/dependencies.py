from typing import Generator, Optional, Union, Dict, Any
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import ALGORITHM
from app.db.auth_adapter import auth
from app.db.session import get_db
from app.schemas.token import TokenPayload
from app.schemas.user import User as UserSchema

# Determine which backend to use
import os
USE_SUPABASE = os.environ.get("USE_SUPABASE", "").lower() == "true"

# Create OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login"
)


def get_current_user(
    db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)
) -> Union[Dict[str, Any], UserSchema]:
    """
    Get the current user based on the JWT token.
    """
    try:
        # Decode JWT token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        token_data = TokenPayload(**payload)
    except (jwt.JWTError, ValidationError):
        # Invalid token
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
        )
    
    # Get user
    user = auth.get(db, id=token_data.sub)
    if not user:
        # User not found
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    # Return user
    return user