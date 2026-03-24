"""add missing comprehension metrics columns

Revision ID: a1c2f9d4b6e7
Revises: 3720783b8af9
Create Date: 2026-03-21 12:10:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a1c2f9d4b6e7'
down_revision: Union[str, Sequence[str], None] = '3720783b8af9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('comprehension_questions', sa.Column('total_words', sa.Integer(), nullable=True))
    op.add_column('comprehension_questions', sa.Column('ideal_time_to_read', sa.Integer(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('comprehension_questions', 'ideal_time_to_read')
    op.drop_column('comprehension_questions', 'total_words')
