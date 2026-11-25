"""drop kinopoisk and sources without imdb_id

Revision ID: c4777b8b364f
Revises: 07027472b354
Create Date: 2026-11-25 00:14:37.352752

"""

import logging
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c4777b8b364f"
down_revision: Union[str, Sequence[str], None] = "07027472b354"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

logger = logging.getLogger("alembic.runtime.migration")

TABLE = "movie_sources"
CHECK_NAME = "check_imdb_or_kp_id"


def upgrade() -> None:
    conn = op.get_bind()

    stats = conn.execute(sa.text(f"""
            SELECT
                count(*)                                                        AS total,
                count(*) FILTER (WHERE imdb_id IS NULL)                         AS null_imdb,
                count(*) FILTER (WHERE iframe_url IS NULL)                      AS null_iframe,
                count(*) FILTER (WHERE imdb_id IS NULL OR iframe_url IS NULL)   AS to_delete
            FROM {TABLE}
            """)).one()
    logger.info(
        "movie_sources: total=%s, imdb_id NULL=%s, iframe_url NULL=%s, to delete=%s",
        stats.total,
        stats.null_imdb,
        stats.null_iframe,
        stats.to_delete,
    )

    result = conn.execute(
        sa.text(f"DELETE FROM {TABLE} WHERE imdb_id IS NULL OR iframe_url IS NULL")
    )
    if result.rowcount != stats.to_delete:
        raise RuntimeError(
            f"Expected to delete {stats.to_delete} rows, deleted {result.rowcount}"
        )

    remaining = conn.execute(
        sa.text(
            f"SELECT count(*) FROM {TABLE} "
            "WHERE imdb_id IS NULL OR iframe_url IS NULL"
        )
    ).scalar_one()
    if remaining:
        raise RuntimeError(
            f"{remaining} rows with NULL imdb_id/iframe_url still present"
        )

    op.drop_constraint(CHECK_NAME, TABLE, type_="check")

    op.alter_column(TABLE, "imdb_id", existing_type=sa.Text(), nullable=False)
    op.alter_column(TABLE, "iframe_url", existing_type=sa.Text(), nullable=False)
    op.drop_column(TABLE, "kp_id")

    inspector = sa.inspect(conn)
    columns = {c["name"]: c for c in inspector.get_columns(TABLE)}
    if "kp_id" in columns:
        raise RuntimeError("kp_id column was not dropped")
    for name in ("imdb_id", "iframe_url"):
        if columns[name]["nullable"]:
            raise RuntimeError(f"{name} is still nullable")
    if any(c["name"] == CHECK_NAME for c in inspector.get_check_constraints(TABLE)):
        raise RuntimeError(f"{CHECK_NAME} was not dropped")


def downgrade() -> None:
    op.add_column(TABLE, sa.Column("kp_id", sa.Text(), nullable=True))
    op.alter_column(TABLE, "iframe_url", existing_type=sa.Text(), nullable=True)
    op.alter_column(TABLE, "imdb_id", existing_type=sa.Text(), nullable=True)
    op.create_check_constraint(
        CHECK_NAME,
        TABLE,
        "(imdb_id IS NOT NULL OR kp_id IS NOT NULL)",
    )
