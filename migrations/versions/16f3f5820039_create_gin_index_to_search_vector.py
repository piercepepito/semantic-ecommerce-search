"""create gin index to search vector

Revision ID: 16f3f5820039
Revises: 9500909a2f51
Create Date: 2026-12-06 14:54:18.468983

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '16f3f5820039'
down_revision: Union[str, Sequence[str], None] = '9500909a2f51'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute(
        """
        CREATE INDEX product_search_vector_idx
        ON products
        USING GIN(search_vector)
        """
    )


def downgrade() -> None:
    """Downgrade schema."""
    pass