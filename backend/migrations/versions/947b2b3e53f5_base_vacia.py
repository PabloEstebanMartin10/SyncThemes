"""base vacia

Revision ID: 947b2b3e53f5
Revises:
Create Date: 2026-12-21 12:28:34.975156

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "947b2b3e53f5"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""


def downgrade() -> None:
    """Downgrade schema."""
