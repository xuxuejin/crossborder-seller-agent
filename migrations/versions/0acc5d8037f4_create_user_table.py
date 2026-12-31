"""create user table

Revision ID: 0acc5d8037f4
Revises: 35ff9bb84b25
Create Date: 2026-12-31 16:09:25.320309

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0acc5d8037f4"
down_revision: str | Sequence[str] | None = "35ff9bb84b25"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "users",
        sa.Column("username", sa.String(length=64), nullable=False, comment="用户姓名"),
        sa.Column("nickname", sa.String(length=64), nullable=False, comment="用户昵称"),
        sa.Column(
            "avatar", sa.String(length=255), nullable=False, comment="用户头像URL"
        ),
        sa.Column(
            "phone_number", sa.String(length=32), nullable=False, comment="手机号"
        ),
        sa.Column("email", sa.String(length=64), nullable=False, comment="用户邮箱"),
        sa.Column(
            "password", sa.String(length=255), nullable=False, comment="密码哈希值"
        ),
        sa.Column("is_admin", sa.Boolean(), nullable=False, comment="是否为管理员"),
        sa.Column(
            "gender",
            sa.SmallInteger(),
            nullable=False,
            comment="性别:1=男, 2=女, 0=未知",
        ),
        sa.Column(
            "login_ip", sa.String(length=64), nullable=False, comment="上次登录IP"
        ),
        sa.Column(
            "id", sa.BigInteger(), autoincrement=True, nullable=False, comment="主键ID"
        ),
        sa.Column(
            "create_time",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
            comment="create time",
        ),
        sa.Column(
            "update_time",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
            comment="update time",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)
    op.create_index(
        op.f("ix_users_phone_number"), "users", ["phone_number"], unique=True
    )
    op.create_index(op.f("ix_users_username"), "users", ["username"], unique=True)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_users_username"), table_name="users")
    op.drop_index(op.f("ix_users_phone_number"), table_name="users")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")
