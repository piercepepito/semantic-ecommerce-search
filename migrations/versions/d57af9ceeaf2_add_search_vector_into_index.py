"""add search vector into index

Revision ID: d57af9ceeaf2
Revises: 6cd6596c5931
Create Date: 2026-12-06 15:00:37.856803

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'd57af9ceeaf2'
down_revision: Union[str, Sequence[str], None] = '6cd6596c5931'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute(
        """
        CREATE INDEX product_search_keyword_idx
        ON eval_products
        USING GIN(search_vector)
        """
    )


def downgrade() -> None:
    """Downgrade schema."""
    pass