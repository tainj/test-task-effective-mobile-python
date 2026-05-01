from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models import User
from app.services.user import UserService
from app.services.authorization import AuthorizationService


def get_current_user(
    authorization: str = Header(None),
    db: Session = Depends(get_db),
) -> User:
    """
    Dependency to get current authenticated user.
    Expects: Authorization: Bearer {token}
    Returns 401 if not authenticated, 403 if user is inactive.
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header missing",
        )

    try:
        # Extract token from "Bearer {token}"
        scheme, token = authorization.split(" ")
        if scheme.lower() != "bearer":
            raise ValueError("Invalid scheme")
        
        # Decode JWT
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        if not user_id:
            raise ValueError("Invalid token payload")
        
        # Get user from DB
        service = UserService(db)
        user = service.get_by_id(int(user_id))
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive",
            )
        
        return user
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
        )


def require_permission(element_name: str, action: str):
    """Dependency factory that enforces RBAC permission for the current user.

    Usage: Depends(require_permission('items','read'))
    """

    def _dependency(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
        authz = AuthorizationService(db)
        allowed = authz.has_permission(current_user, element_name, action)
        if not allowed:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
        return True

    return _dependency


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require admin role for protected admin endpoints."""
    role = getattr(current_user, "role", None)
    if not role or role.name != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user
