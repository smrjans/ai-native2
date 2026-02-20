"""
Authentication API endpoints for HelpDeskPro RAG system.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from typing import Dict, Any

from app.core.dependencies import get_database
from app.core.security import (
    verify_password,
    get_password_hash,
    create_user_token,
    get_current_user
)
from app.models.schemas import (
    UserLogin,
    UserRegister,
    TokenResponse,
    UserResponse
)
from app.core.exceptions import HelpDeskProException

router = APIRouter()
security = HTTPBearer()


@router.post("/login", response_model=TokenResponse, tags=["authentication"])
async def login(
    user_credentials: UserLogin,
    db: Session = Depends(get_database)
) -> TokenResponse:
    """
    Authenticate user and return access token.
    
    Args:
        user_credentials: User login credentials
        db: Database session
        
    Returns:
        Token response with access token and user info
        
    Raises:
        HTTPException: If credentials are invalid
    """
    # For demo purposes, we'll use a simple hardcoded user
    # In production, this would query the database
    if user_credentials.email == "agent@helpdeskpro.com" and user_credentials.password == "password":
        user_id = "demo-agent-123"
        token_data = create_user_token(user_id, user_credentials.email)
        return TokenResponse(**token_data)
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid email or password",
        headers={"WWW-Authenticate": "Bearer"},
    )


@router.post("/register", response_model=UserResponse, tags=["authentication"])
async def register(
    user_data: UserRegister,
    db: Session = Depends(get_database)
) -> UserResponse:
    """
    Register a new user.
    
    Args:
        user_data: User registration data
        db: Database session
        
    Returns:
        Created user information
        
    Raises:
        HTTPException: If user already exists or validation fails
    """
    # For demo purposes, we'll simulate user creation
    # In production, this would create a user in the database
    if user_data.email == "agent@helpdeskpro.com":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already exists"
        )
    
    # Simulate user creation
    user_id = f"user-{hash(user_data.email) % 10000}"
    hashed_password = get_password_hash(user_data.password)
    
    return UserResponse(
        id=user_id,
        email=user_data.email,
        name=user_data.name,
        role="agent",
        created_at="2024-01-15T10:30:00Z"
    )


@router.post("/refresh", response_model=TokenResponse, tags=["authentication"])
async def refresh_token(
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> TokenResponse:
    """
    Refresh access token.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        New token response
    """
    token_data = create_user_token(
        current_user["user_id"],
        current_user["email"]
    )
    return TokenResponse(**token_data)


@router.post("/logout", tags=["authentication"])
async def logout(
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, str]:
    """
    Logout user (invalidate token).
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Logout confirmation message
    """
    # In production, you would add the token to a blacklist
    return {"message": "Successfully logged out"}


@router.get("/me", response_model=UserResponse, tags=["authentication"])
async def get_current_user_info(
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> UserResponse:
    """
    Get current user information.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Current user information
    """
    return UserResponse(
        id=current_user["user_id"],
        email=current_user["email"],
        name="Demo Agent",
        role="agent",
        created_at="2024-01-15T10:30:00Z"
    )










