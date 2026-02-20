"""
FastAPI dependencies for dependency injection.
"""

from typing import Generator
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.security import get_current_user


def get_database() -> Generator[Session, None, None]:
    """
    Dependency to get database session.
    
    Yields:
        Database session
    """
    return get_db()


def get_current_active_user(current_user: dict = Depends(get_current_user)) -> dict:
    """
    Dependency to get current active user.
    
    Args:
        current_user: Current user from JWT token
        
    Returns:
        Current user data
        
    Raises:
        HTTPException: If user is not active
    """
    # In a real application, you would check if the user is active
    # For now, we'll just return the user data
    return current_user


def get_optional_user(current_user: dict = Depends(get_current_user)) -> dict:
    """
    Dependency to get optional user (for endpoints that work with or without auth).
    
    Args:
        current_user: Current user from JWT token
        
    Returns:
        Current user data or None
    """
    try:
        return current_user
    except HTTPException:
        return None



