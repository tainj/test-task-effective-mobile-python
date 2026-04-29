from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from . import Base


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False, unique=True)
    description = Column(String(255), nullable=True)

    users = relationship('User', back_populates='role', cascade='all, delete-orphan')
    rules = relationship('AccessRoleRule', back_populates='role', cascade='all, delete-orphan')
