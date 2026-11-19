from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import UUID as SqlAlchemyUUID
from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class MoviesTable(Base):
    __tablename__ = "movies"

    id: Mapped[UUID] = mapped_column(SqlAlchemyUUID, primary_key=True)
    imdb_id: Mapped[str] = mapped_column(Text, nullable=False, unique=True)

    title: Mapped[str] = mapped_column(Text, nullable=False)
    original_title: Mapped[str] = mapped_column(Text, nullable=False)
    overview: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    poster_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )


class MovieSourcesTable(Base):
    __tablename__ = "movie_sources"
    __table_args__ = (
        CheckConstraint(
            "(imdb_id IS NOT NULL OR kp_id IS NOT NULL)",
            name="check_imdb_or_kp_id",
        ),
    )

    id: Mapped[UUID] = mapped_column(SqlAlchemyUUID, primary_key=True)
    provider_movie_id: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    movie_id: Mapped[Optional[str]] = mapped_column(
        ForeignKey("movies.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )

    imdb_id: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    kp_id: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    translation_title: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    iframe_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    mapping_attempted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
