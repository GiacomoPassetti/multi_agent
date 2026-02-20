"""Authentication router with OAuth2 endpoints."""
import secrets
from datetime import timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import RedirectResponse
from app.config import settings
from app.models import Token, User, UserCreate
from app.database import get_user, create_user
from app.auth.utils import authenticate_user, create_access_token
from app.auth.oauth2 import (
    get_current_active_user,
    get_google_auth_url,
    get_github_auth_url,
    exchange_google_code,
    exchange_github_code
)


router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(user: UserCreate):
    """Register a new user.
    
    Args:
        user: User creation data
        
    Returns:
        Access token
        
    Raises:
        HTTPException: If user already exists
    """
    # Check if user already exists
    existing_user = get_user(user.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create user
    db_user = create_user(user)
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": db_user.email}, expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer")


@router.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """OAuth2 password flow login.
    
    Args:
        form_data: OAuth2 form data with username and password
        
    Returns:
        Access token
        
    Raises:
        HTTPException: If authentication fails
    """
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=User)
async def get_me(current_user: User = Depends(get_current_active_user)):
    """Get current user information.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Current user data
    """
    return current_user


@router.get("/login/google")
async def login_google():
    """Redirect to Google OAuth2 login.
    
    Returns:
        Redirect to Google authorization URL
    """
    auth_url = get_google_auth_url()
    return RedirectResponse(url=auth_url)


@router.get("/login/github")
async def login_github():
    """Redirect to GitHub OAuth2 login.
    
    Returns:
        Redirect to GitHub authorization URL
    """
    auth_url = get_github_auth_url()
    return RedirectResponse(url=auth_url)


@router.get("/callback")
async def oauth_callback(code: str, state: Optional[str] = None):
    """Handle OAuth2 provider callback.
    
    Args:
        code: Authorization code from provider
        state: State parameter (provider name)
        
    Returns:
        Access token
        
    Raises:
        HTTPException: If callback handling fails
    """
    if not state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing state parameter"
        )
    
    # Exchange code for user info based on provider
    if state == "google":
        user_info = await exchange_google_code(code)
        email = user_info.get("email")
        full_name = user_info.get("name")
    elif state == "github":
        user_info = await exchange_github_code(code)
        email = user_info.get("email")
        full_name = user_info.get("name") or user_info.get("login")
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid provider"
        )
    
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email not provided by OAuth provider"
        )
    
    # Get or create user
    user = get_user(email)
    if not user:
        # Create new user
        user_create = UserCreate(
            email=email,
            full_name=full_name,
            password=secrets.token_urlsafe(32)  # OAuth users get a random unusable password
        )
        user = create_user(user_create)
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer")
