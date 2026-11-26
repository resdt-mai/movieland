"""prepare tables for series

Revision ID: 1c557dd3f723
Revises: c4777b8b364f
Create Date: 2026-11-25 17:11:05.781870

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "1c557dd3f723"
down_revision: Union[str, Sequence[str], None] = "c4777b8b364f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "movies",
        sa.Column("title_type", sa.Text(), nullable=False, server_default="MOVIE"),
    )
    op.add_column(
        "movies",
        sa.Column("status", sa.Text(), nullable=False, server_default="COMPLETED"),
    )
    op.alter_column("movies", "title_type", server_default=None)
    op.alter_column("movies", "status", server_default=None)
    op.create_check_constraint(
        "ck_movies_title_type",
        "movies",
        "title_type IN ('MOVIE', 'TV_SERIES')",
    )
    op.create_check_constraint(
        "ck_movies_status",
        "movies",
        "status IN ('RUNNING', 'COMPLETED')",
    )

    op.add_column(
        "movie_sources",
        sa.Column("season_number", sa.Integer(), nullable=True),
    )
    op.add_column(
        "movie_sources",
        sa.Column("episode_number", sa.Integer(), nullable=True),
    )
    op.create_check_constraint(
        "ck_movie_sources_position_pair",
        "movie_sources",
        "(season_number IS NULL) = (episode_number IS NULL)",
    )
    op.create_check_constraint(
        "ck_movie_sources_position_non_negative",
        "movie_sources",
        "season_number >= 0 AND episode_number >= 0",
    )
    op.drop_constraint(
        "movie_sources_provider_movie_id_key",
        "movie_sources",
        type_="unique",
    )
    op.create_unique_constraint(
        "uq_movie_sources_key",
        "movie_sources",
        ["provider_movie_id", "season_number", "episode_number"],
        postgresql_nulls_not_distinct=True,
    )


def downgrade() -> None:
    bind = op.get_bind()
    has_series = bind.execute(
        sa.text(
            "SELECT EXISTS (SELECT 1 FROM movie_sources WHERE season_number IS NOT NULL)"
        )
    ).scalar()
    if has_series:
        raise RuntimeError("Cannot downgrade: series rows exist in movie_sources")

    op.drop_constraint("uq_movie_sources_key", "movie_sources", type_="unique")
    op.create_unique_constraint(
        "movie_sources_provider_movie_id_key",
        "movie_sources",
        ["provider_movie_id"],
    )
    op.drop_constraint(
        "ck_movie_sources_position_non_negative",
        "movie_sources",
        type_="check",
    )
    op.drop_constraint("ck_movie_sources_position_pair", "movie_sources", type_="check")
    op.drop_column("movie_sources", "episode_number")
    op.drop_column("movie_sources", "season_number")

    op.drop_constraint("ck_movies_status", "movies", type_="check")
    op.drop_constraint("ck_movies_title_type", "movies", type_="check")
    op.drop_column("movies", "status")
    op.drop_column("movies", "title_type")
