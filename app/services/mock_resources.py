from decimal import Decimal
from typing import Any, Optional

from app.models import User
from app.services.authorization import AuthorizationService
from sqlalchemy.orm import Session


MOCK_ITEMS: list[dict[str, Any]] = [
    {"id": 1, "name": "Item 1", "description": "First mock item", "owner_id": 1},
    {"id": 2, "name": "Item 2", "description": "Second mock item", "owner_id": 2},
    {"id": 3, "name": "Item 3", "description": "Third mock item", "owner_id": 1},
]

MOCK_ORDERS: list[dict[str, Any]] = [
    {"id": 1, "title": "Order 1", "total": Decimal("100.50"), "description": "First mock order", "owner_id": 1},
    {"id": 2, "title": "Order 2", "total": Decimal("250.00"), "description": "Second mock order", "owner_id": 2},
]


class MockResourceService:
    def __init__(self, db: Session):
        self.db = db
        self.authz = AuthorizationService(db)

    def _collection(self, resource: str) -> list[dict[str, Any]]:
        if resource == "items":
            return MOCK_ITEMS
        if resource == "orders":
            return MOCK_ORDERS
        raise ValueError(f"Unknown resource: {resource}")

    def list_resources(self, user: User, resource: str) -> list[dict[str, Any]]:
        collection = self._collection(resource)
        has_read_all = self.authz.has_permission(user, resource, "read")
        if has_read_all:
            return collection
        return [item for item in collection if item["owner_id"] == user.id]

    def get_resource(self, user: User, resource: str, resource_id: int) -> Optional[dict[str, Any]]:
        collection = self._collection(resource)
        record = next((item for item in collection if item["id"] == resource_id), None)
        if not record:
            return None
        if not self.authz.has_permission(user, resource, "read", owner_id=record["owner_id"]):
            return None
        return record

    def create_resource(self, user: User, resource: str, payload: dict[str, Any]) -> dict[str, Any]:
        collection = self._collection(resource)
        if not self.authz.has_permission(user, resource, "create"):
            raise PermissionError("Permission denied")

        next_id = max((item["id"] for item in collection), default=0) + 1
        record = {"id": next_id, "owner_id": user.id, **payload}
        collection.append(record)
        return record

    def update_resource(self, user: User, resource: str, resource_id: int, payload: dict[str, Any]) -> Optional[dict[str, Any]]:
        collection = self._collection(resource)
        record = next((item for item in collection if item["id"] == resource_id), None)
        if not record:
            return None
        if not self.authz.has_permission(user, resource, "update", owner_id=record["owner_id"]):
            return None
        record.update({k: v for k, v in payload.items() if v is not None})
        return record

    def delete_resource(self, user: User, resource: str, resource_id: int) -> bool:
        collection = self._collection(resource)
        record = next((item for item in collection if item["id"] == resource_id), None)
        if not record:
            return False
        if not self.authz.has_permission(user, resource, "delete", owner_id=record["owner_id"]):
            return False
        collection.remove(record)
        return True
