from sqlalchemy.orm import declarative_base

Base = declarative_base()

# import models so that Base.metadata has them registered for Alembic autogenerate
from .role import Role  # noqa: F401
from .user import User  # noqa: F401
from .element import BusinessElement  # noqa: F401
from .rule import AccessRoleRule  # noqa: F401
from .session import UserSession  # noqa: F401
