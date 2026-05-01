from fastapi import HTTPException, status


class NotAuthenticatedException(HTTPException):
    """User is not authenticated (401)."""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )


class PermissionDeniedException(HTTPException):
    """User does not have permission for this resource (403)."""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )


class UserNotFound(HTTPException):
    """User not found (404)."""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )


class UserAlreadyExists(HTTPException):
    """User with this email or username already exists (400)."""
    def __init__(self, detail: str = "User already exists"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
        )


class InvalidCredentials(HTTPException):
    """Invalid email or password (401)."""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
