"""seed rbac data

Revision ID: 8b7a7e3d2c11
Revises: 3db6131acca1
Create Date: 2026-05-01 00:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '8b7a7e3d2c11'
down_revision: Union[str, Sequence[str], None] = '3db6131acca1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


ROLE_ROWS = [
    {"name": "admin", "description": "Administrator"},
    {"name": "manager", "description": "Manager"},
    {"name": "user", "description": "Regular user"},
    {"name": "guest", "description": "Guest user"},
]

ELEMENT_ROWS = [
    {"name": "users", "description": "User accounts"},
    {"name": "items", "description": "Mock items"},
    {"name": "orders", "description": "Mock orders"},
    {"name": "access_rules", "description": "Access rules management"},
]

RULE_MATRIX = {
    "admin": {
        "users": dict(read_permission=True, read_all_permission=True, create_permission=True, update_permission=True, update_all_permission=True, delete_permission=True, delete_all_permission=True),
        "items": dict(read_permission=True, read_all_permission=True, create_permission=True, update_permission=True, update_all_permission=True, delete_permission=True, delete_all_permission=True),
        "orders": dict(read_permission=True, read_all_permission=True, create_permission=True, update_permission=True, update_all_permission=True, delete_permission=True, delete_all_permission=True),
        "access_rules": dict(read_permission=True, read_all_permission=True, create_permission=True, update_permission=True, update_all_permission=True, delete_permission=True, delete_all_permission=True),
    },
    "manager": {
        "users": dict(read_permission=True, read_all_permission=True, create_permission=False, update_permission=False, update_all_permission=False, delete_permission=False, delete_all_permission=False),
        "items": dict(read_permission=True, read_all_permission=True, create_permission=True, update_permission=True, update_all_permission=True, delete_permission=False, delete_all_permission=False),
        "orders": dict(read_permission=True, read_all_permission=True, create_permission=True, update_permission=True, update_all_permission=True, delete_permission=False, delete_all_permission=False),
        "access_rules": dict(read_permission=False, read_all_permission=False, create_permission=False, update_permission=False, update_all_permission=False, delete_permission=False, delete_all_permission=False),
    },
    "user": {
        "users": dict(read_permission=True, read_all_permission=False, create_permission=False, update_permission=True, update_all_permission=False, delete_permission=False, delete_all_permission=False),
        "items": dict(read_permission=True, read_all_permission=False, create_permission=True, update_permission=True, update_all_permission=False, delete_permission=True, delete_all_permission=False),
        "orders": dict(read_permission=True, read_all_permission=False, create_permission=True, update_permission=True, update_all_permission=False, delete_permission=True, delete_all_permission=False),
        "access_rules": dict(read_permission=False, read_all_permission=False, create_permission=False, update_permission=False, update_all_permission=False, delete_permission=False, delete_all_permission=False),
    },
    "guest": {
        "users": dict(read_permission=False, read_all_permission=False, create_permission=False, update_permission=False, update_all_permission=False, delete_permission=False, delete_all_permission=False),
        "items": dict(read_permission=True, read_all_permission=True, create_permission=False, update_permission=False, update_all_permission=False, delete_permission=False, delete_all_permission=False),
        "orders": dict(read_permission=True, read_all_permission=False, create_permission=False, update_permission=False, update_all_permission=False, delete_permission=False, delete_all_permission=False),
        "access_rules": dict(read_permission=False, read_all_permission=False, create_permission=False, update_permission=False, update_all_permission=False, delete_permission=False, delete_all_permission=False),
    },
}


def _get_id(bind, table_name: str, name: str) -> int:
    row = bind.execute(sa.text(f"SELECT id FROM {table_name} WHERE name = :name"), {"name": name}).first()
    if row is None:
        raise RuntimeError(f"Missing {table_name} row for name={name}")
    return int(row[0])


def upgrade() -> None:
    bind = op.get_bind()

    for row in ROLE_ROWS:
        bind.execute(
            sa.text(
                """
                INSERT INTO roles (name, description)
                VALUES (:name, :description)
                ON CONFLICT (name) DO NOTHING
                """
            ),
            row,
        )

    for row in ELEMENT_ROWS:
        bind.execute(
            sa.text(
                """
                INSERT INTO business_elements (name, description)
                VALUES (:name, :description)
                ON CONFLICT (name) DO NOTHING
                """
            ),
            row,
        )

    for role_name, elements in RULE_MATRIX.items():
        role_id = _get_id(bind, "roles", role_name)
        for element_name, permissions in elements.items():
            element_id = _get_id(bind, "business_elements", element_name)
            params = {
                "role_id": role_id,
                "element_id": element_id,
                **permissions,
            }
            bind.execute(
                sa.text(
                    """
                    INSERT INTO access_roles_rules (
                        role_id,
                        element_id,
                        read_permission,
                        read_all_permission,
                        create_permission,
                        update_permission,
                        update_all_permission,
                        delete_permission,
                        delete_all_permission
                    )
                    VALUES (
                        :role_id,
                        :element_id,
                        :read_permission,
                        :read_all_permission,
                        :create_permission,
                        :update_permission,
                        :update_all_permission,
                        :delete_permission,
                        :delete_all_permission
                    )
                    ON CONFLICT (role_id, element_id) DO UPDATE SET
                        read_permission = EXCLUDED.read_permission,
                        read_all_permission = EXCLUDED.read_all_permission,
                        create_permission = EXCLUDED.create_permission,
                        update_permission = EXCLUDED.update_permission,
                        update_all_permission = EXCLUDED.update_all_permission,
                        delete_permission = EXCLUDED.delete_permission,
                        delete_all_permission = EXCLUDED.delete_all_permission
                    """
                ),
                params,
            )


def downgrade() -> None:
    bind = op.get_bind()
    bind.execute(sa.text("DELETE FROM access_roles_rules"))
    bind.execute(sa.text("DELETE FROM business_elements WHERE name IN ('users', 'items', 'orders', 'access_rules')"))
    bind.execute(sa.text("DELETE FROM roles WHERE name IN ('admin', 'manager', 'user', 'guest')"))
