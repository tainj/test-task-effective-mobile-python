from sqlalchemy.orm import Session
from typing import Optional

from app.models import BusinessElement, AccessRoleRule, Role, User


class AuthorizationService:
    """Service to check RBAC permissions for users on elements."""

    def __init__(self, db: Session):
        self.db = db

    def _get_element_by_name(self, name: str) -> Optional[BusinessElement]:
        return self.db.query(BusinessElement).filter(BusinessElement.name == name).first()

    def _get_rule(self, user: User, element_name: str) -> Optional[AccessRoleRule]:
        if not user or not user.role_id:
            return None

        element = self._get_element_by_name(element_name)
        if not element:
            return None

        return (
            self.db.query(AccessRoleRule)
            .filter(AccessRoleRule.role_id == user.role_id)
            .filter(AccessRoleRule.element_id == element.id)
            .first()
        )

    def get_rule(self, user: User, element_name: str) -> Optional[AccessRoleRule]:
        """Public helper for endpoints that need to inspect read_all/read permissions."""
        return self._get_rule(user, element_name)

    def has_permission(
        self,
        user: User,
        element_name: str,
        action: str,
        owner_id: Optional[int] = None,
    ) -> bool:
        """Return True if user has given action permission on element.

        action in {'read','create','update','delete'}
        """
        rule = self._get_rule(user, element_name)
        if not rule:
            return False

        if action == "read" and owner_id is None:
            return bool(rule.read_permission or rule.read_all_permission)

        if action == "read":
            if rule.read_all_permission:
                return True
            return bool(rule.read_permission and owner_id is not None and owner_id == user.id)

        if action == "create":
            return bool(rule.create_permission)

        if action == "update":
            if rule.update_all_permission:
                return True
            return bool(rule.update_permission and owner_id is not None and owner_id == user.id)

        if action == "delete":
            if rule.delete_all_permission:
                return True
            return bool(rule.delete_permission and owner_id is not None and owner_id == user.id)

        return False

    def can_read_all(self, user: User, element_name: str) -> bool:
        rule = self._get_rule(user, element_name)
        return bool(rule and rule.read_all_permission)
