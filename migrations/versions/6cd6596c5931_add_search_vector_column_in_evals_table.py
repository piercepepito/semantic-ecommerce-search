"""add search vector column in evals table

Revision ID: 6cd6596c5931
Revises: 16f3f5820039
Create Date: 2026-12-06 14:56:48.510165

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '6cd6596c5931'
down_revision: Union[str, Sequence[str], None] = '16f3f5820039'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute(
        """
        ALTER TABLE eval_products
        ADD COLUMN search_vector TSVECTOR
        GENERATED ALWAYS AS (
            to_tsvector(
                'english'::regconfig,
                COALESCE(name, '') || ' ' ||
                COALESCE(description, '') || ' ' ||
                COALESCE(brand, '') || ' ' ||
                COALESCE(category, '')
            )
            ) STORED;
        """
    )


def downgrade() -> None:
    """Downgrade schema."""
    pass