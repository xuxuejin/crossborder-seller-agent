"""upgrade pk and fk to bigint

Revision ID: 554ef8f10041
Revises: 0acc5d8037f4
Create Date: 2026-12-31 18:38:40.278456

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = "554ef8f10041"
down_revision: str | Sequence[str] | None = "0acc5d8037f4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_constraint("listing_drafts_ibfk_1", "listing_drafts", type_="foreignkey")

    op.alter_column(
        "source_items",
        "id",
        existing_type=mysql.INTEGER(),
        type_=sa.BigInteger(),
        existing_comment="主键ID",
        existing_nullable=False,
        autoincrement=True,
    )
    op.alter_column(
        "listing_drafts",
        "id",
        existing_type=mysql.INTEGER(),
        type_=sa.BigInteger(),
        existing_comment="主键ID",
        existing_nullable=False,
        autoincrement=True,
    )
    op.alter_column(
        "listing_drafts",
        "source_item_id",
        existing_type=mysql.INTEGER(),
        type_=sa.BigInteger(),
        existing_comment="关联的原始采集商品ID（source_items.id）",
        existing_nullable=False,
    )

    op.create_foreign_key(
        "listing_drafts_ibfk_1",
        "listing_drafts",
        "source_items",
        ["source_item_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    op.drop_constraint("listing_drafts_ibfk_1", "listing_drafts", type_="foreignkey")

    op.alter_column(
        "listing_drafts",
        "source_item_id",
        existing_type=sa.BigInteger(),
        type_=mysql.INTEGER(),
        existing_comment="关联的原始采集商品ID（source_items.id）",
        existing_nullable=False,
    )
    op.alter_column(
        "listing_drafts",
        "id",
        existing_type=sa.BigInteger(),
        type_=mysql.INTEGER(),
        existing_comment="主键ID",
        existing_nullable=False,
        autoincrement=True,
    )
    op.alter_column(
        "source_items",
        "id",
        existing_type=sa.BigInteger(),
        type_=mysql.INTEGER(),
        existing_comment="主键ID",
        existing_nullable=False,
        autoincrement=True,
    )

    op.create_foreign_key(
        "listing_drafts_ibfk_1",
        "listing_drafts",
        "source_items",
        ["source_item_id"],
        ["id"],
        ondelete="CASCADE",
    )
