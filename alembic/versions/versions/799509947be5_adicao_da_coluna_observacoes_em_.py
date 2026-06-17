"""Adicao da coluna observacoes em agendamentos

Revision ID: 799509947be5
Revises: 60219089979c
Create Date: 2026-06-17 16:22:21.963018

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '799509947be5'
down_revision: Union[str, Sequence[str], None] = '60219089979c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
