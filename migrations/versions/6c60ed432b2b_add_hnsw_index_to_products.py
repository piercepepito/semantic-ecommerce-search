"""add_hnsw_index_to_products

Revision ID: 6c60ed432b2b
Revises: 61f6e8783664
Create Date: 2026-12-04 10:58:24.566433

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6c60ed432b2b'
down_revision: Union[str, Sequence[str], None] = '61f6e8783664'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Convert embedding column into an index for faster searches"""
    op.execute(
        """
        CREATE INDEX products_embedding_idx
        ON products
        USING hnsw(embedding vector_cosine_ops)
        """
    )


def downgrade() -> None:
    """Downgrade schema."""
    pass