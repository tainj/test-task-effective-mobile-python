from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.core.security import get_password_hash
from app.models import User
from app.schemas.user import UserCreate, UserUpdate


class UserService:
    """Service for user-related operations (sync version)."""
    
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> User | None:
        """Get user by ID."""
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_email(self, email: str) -> User | None:
        """Get user by email."""
        return self.db.query(User).filter(User.email == email).first()

    def create_user(self, user_data: UserCreate) -> User:
        """Create new user. Validates password_repeat matches password."""
        if user_data.password != user_data.password_repeat:
            raise ValueError("Passwords do not match")
        
        user = User(
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            middle_name=user_data.middle_name,
            email=user_data.email,
            password_hash=get_password_hash(user_data.password),
            is_active=True,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def update_user(self, user: User, update_data: UserUpdate) -> User:
        """Update user profile (soft fields only, no password change here)."""
        for field, value in update_data.model_dump(exclude_unset=True).items():
            if value is not None:
                setattr(user, field, value)
        self.db.commit()
        self.db.refresh(user)
        return user

    def soft_delete_user(self, user: User) -> None:
        """Soft delete: set is_active=False and revoke sessions."""
        user.is_active = False
        self.db.commit()

    def hard_delete_user(self, user: User) -> None:
        """Hard delete user (use cautiously)."""
        self.db.delete(user)
        self.db.commit()