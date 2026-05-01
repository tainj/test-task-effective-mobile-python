"""seed demo users

Revision ID: aa12d4d5f7b9
Revises: 8b7a7e3d2c11
Create Date: 2026-05-01 00:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'aa12d4d5f7b9'
down_revision: Union[str, Sequence[str], None] = '8b7a7e3d2c11'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


USER_ROWS = [
    {
        "email": "admin@example.com",
        "first_name": "Admin",
        "last_name": "User",
        "middle_name": None,
        "password_hash": "$2b$12$rFrur6Rb5FbCdg5u/JQP8esfW.00E9/RTVt6VX3IgRxP/A0fjDzoG",
        "role_name": "admin",
    },
    {
        "email": "manager@example.com",
        "first_name": "Manager",
        "last_name": "User",
        "middle_name": None,
        "password_hash": "$2b$12$3uaR3a5zfgPuNh1ksl8.FOKXfeHVOClopRZmxN.ObGPCFCVhFZHKO",
        "role_name": "manager",
    },
    {
        "email": "user@example.com",
        "first_name": "Regular",
        "last_name": "User",
        "middle_name": None,
        "password_hash": "$2b$12$TMXrRZEHm33mUPDdfBzlx.fd6GqmAfx9GKRQuNMu2OirwLjkLyZBy",
        "role_name": "user",
    },
    {
        "email": "guest@example.com",
        "first_name": "Guest",
        "last_name": "User",
        "middle_name": None,
        "password_hash": "$2b$12$ZAT3TvWFy2XOmLgZCIN1TO/5nNc4NtGgY5hDGg98xQZKzX0qfIQ3W",
        "role_name": "guest",
    },
]


def _get_id(bind, table_name: str, name: str) -> int:
    row = bind.execute(sa.text(f"SELECT id FROM {table_name} WHERE name = :name"), {"name": name}).first()
    if row is None:
        raise RuntimeError(f"Missing {table_name} row for name={name}")
    return int(row[0])


def upgrade() -> None:
    bind = op.get_bind()
    for row in USER_ROWS:
        role_id = _get_id(bind, "roles", row["role_name"])
        bind.execute(
            sa.text(
                """
                INSERT INTO users (
                    email,
                    first_name,
                    last_name,
                    middle_name,
                    password_hash,
                    is_active,
                    role_id
                )
                VALUES (
                    :email,
                    :first_name,
                    :last_name,
                    :middle_name,
                    :password_hash,
                    true,
                    :role_id
                )
                ON CONFLICT (email) DO UPDATE SET
                    first_name = EXCLUDED.first_name,
                    last_name = EXCLUDED.last_name,
                    middle_name = EXCLUDED.middle_name,
                    password_hash = EXCLUDED.password_hash,
                    is_active = EXCLUDED.is_active,
                    role_id = EXCLUDED.role_id
                """
            ),
            {
                "email": row["email"],
                "first_name": row["first_name"],
                "last_name": row["last_name"],
                "middle_name": row["middle_name"],
                "password_hash": row["password_hash"],
                "role_id": role_id,
            },
        )


def downgrade() -> None:
    bind = op.get_bind()
    bind.execute(sa.text("DELETE FROM users WHERE email IN ('admin@example.com', 'manager@example.com', 'user@example.com', 'guest@example.com')"))
