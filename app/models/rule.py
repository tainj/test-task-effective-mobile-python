from sqlalchemy import Column, Integer, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

from . import Base


class AccessRoleRule(Base):
    __tablename__ = "access_roles_rules"
    __table_args__ = (
        UniqueConstraint('role_id', 'element_id', name='uq_access_roles_rules_role_element'),
    )

    id = Column(Integer, primary_key=True)
    role_id = Column(Integer, ForeignKey('roles.id'), nullable=False)
    element_id = Column(Integer, ForeignKey('business_elements.id'), nullable=False)

    read_permission = Column(Boolean(), nullable=False, server_default='false')
    read_all_permission = Column(Boolean(), nullable=False, server_default='false')
    create_permission = Column(Boolean(), nullable=False, server_default='false')
    update_permission = Column(Boolean(), nullable=False, server_default='false')
    update_all_permission = Column(Boolean(), nullable=False, server_default='false')
    delete_permission = Column(Boolean(), nullable=False, server_default='false')
    delete_all_permission = Column(Boolean(), nullable=False, server_default='false')

    role = relationship('Role', back_populates='rules')
    element = relationship('BusinessElement')
