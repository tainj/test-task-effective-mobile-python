from sqlalchemy import Column, Integer, String

from . import Base


class BusinessElement(Base):
    __tablename__ = "business_elements"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(String(255), nullable=True)

    rules = []
