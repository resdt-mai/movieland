"""rename table names and columns

Revision ID: 5e219776ac97
Revises: 1c557dd3f723
Create Date: 2026-11-25 17:31:05.884845

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "5e219776ac97"
down_revision: Union[str, Sequence[str], None] = "1c557dd3f723"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# (old table, new table)
TABLES = [
    ("movies", "titles"),
    ("movie_genres", "title_genres"),
    ("movie_sources", "video_sources"),
]

# (table by its NEW name, old column, new column)
COLUMNS = [
    ("titles", "title", "name"),
    ("titles", "original_title", "original_name"),
    ("title_genres", "movie_id", "title_id"),
    ("video_sources", "movie_id", "title_id"),
    ("video_sources", "provider_movie_id", "external_id"),
]

# (table by its NEW name, old constraint name, new constraint name)
CONSTRAINTS = [
    ("titles", "movies_pkey", "titles_pkey"),
    ("titles", "movies_imdb_id_key", "titles_imdb_id_key"),
    ("titles", "ck_movies_title_type", "ck_titles_title_type"),
    ("titles", "ck_movies_status", "ck_titles_status"),
    ("title_genres", "movie_genres_pkey", "title_genres_pkey"),
    ("title_genres", "movie_genres_movie_id_fkey", "title_genres_title_id_fkey"),
    ("title_genres", "movie_genres_genre_id_fkey", "title_genres_genre_id_fkey"),
    ("video_sources", "movie_sources_pkey", "video_sources_pkey"),
    ("video_sources", "movie_sources_movie_id_fkey", "video_sources_title_id_fkey"),
    ("video_sources", "uq_movie_sources_key", "uq_video_sources_key"),
    (
        "video_sources",
        "ck_movie_sources_position_pair",
        "ck_video_sources_position_pair",
    ),
    (
        "video_sources",
        "ck_movie_sources_position_non_negative",
        "ck_video_sources_position_non_negative",
    ),
]

# (old index name, new index name)
INDEXES = [
    ("ix_movies_title_trgm", "ix_titles_name_trgm"),
    ("ix_movies_original_title_trgm", "ix_titles_original_name_trgm"),
    ("ix_movie_genres_genre_id", "ix_title_genres_genre_id"),
    ("ix_movie_sources_movie_id", "ix_video_sources_title_id"),
]


def upgrade() -> None:
    for old, new in TABLES:
        op.rename_table(old, new)
    for table, old, new in COLUMNS:
        op.alter_column(table, old, new_column_name=new)
    for table, old, new in CONSTRAINTS:
        op.execute(f"ALTER TABLE {table} RENAME CONSTRAINT {old} TO {new}")
    for old, new in INDEXES:
        op.execute(f"ALTER INDEX {old} RENAME TO {new}")


def downgrade() -> None:
    for old, new in reversed(INDEXES):
        op.execute(f"ALTER INDEX {new} RENAME TO {old}")
    for table, old, new in reversed(CONSTRAINTS):
        op.execute(f"ALTER TABLE {table} RENAME CONSTRAINT {new} TO {old}")
    for table, old, new in reversed(COLUMNS):
        op.alter_column(table, new, new_column_name=old)
    for old, new in reversed(TABLES):
        op.rename_table(new, old)
