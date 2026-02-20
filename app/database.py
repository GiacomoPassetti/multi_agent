"""Simple in-memory database for the OAuth2 Login System."""
import uuid
from datetime import datetime
from typing import Optional
from passlib.context import CryptContext
from app.models import UserCreate, UserInDB


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Pre-populated with a test user
fake_users_db: dict[str, UserInDB] = {
    "test@example.com": UserInDB(
        id="1",
        email="test@example.com",
        full_name="Test User",
        hashed_password=pwd_context.hash("testpassword"),
        is_active=True,
        created_at=datetime.now()
    )
}


def get_user(email: str) -> Optional[UserInDB]:
    """Get user by email from database.
    
    Args:
        email: User email address
        
    Returns:
        UserInDB if found, None otherwise
    """
    return fake_users_db.get(email)


def create_user(user: UserCreate) -> UserInDB:
    """Create a new user in the database.
    
    Args:
        user: User creation data
        
    Returns:
        Created UserInDB object
    """
    from app.auth.utils import get_password_hash
    
    # Generate new user ID using UUID
    user_id = str(uuid.uuid4())
    
    # Create user in DB
    db_user = UserInDB(
        id=user_id,
        email=user.email,
        full_name=user.full_name,
        hashed_password=get_password_hash(user.password),
        is_active=True,
        created_at=datetime.now()
    )
    
    fake_users_db[user.email] = db_user
    return db_user
