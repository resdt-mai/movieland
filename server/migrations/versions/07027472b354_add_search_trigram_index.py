"""add search trigram index

Revision ID: 07027472b354
Revises: 17a57164ab99
Create Date: 2026-11-22 18:24:11.932929

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "07027472b354"
down_revision: Union[str, Sequence[str], None] = "17a57164ab99"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    op.create_index(
        "ix_movies_original_title_trgm",
        "movies",
        ["original_title"],
        unique=False,
        postgresql_using="gin",
        postgresql_ops={"original_title": "gin_trgm_ops"},
    )
    op.create_index(
        "ix_movies_title_trgm",
        "movies",
        ["title"],
        unique=False,
        postgresql_using="gin",
        postgresql_ops={"title": "gin_trgm_ops"},
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(
        "ix_movies_title_trgm",
        table_name="movies",
        postgresql_using="gin",
        postgresql_ops={"title": "gin_trgm_ops"},
    )
    op.drop_index(
        "ix_movies_original_title_trgm",
        table_name="movies",
        postgresql_using="gin",
        postgresql_ops={"original_title": "gin_trgm_ops"},
    )
