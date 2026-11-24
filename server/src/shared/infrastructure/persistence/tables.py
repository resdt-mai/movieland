import uuid
from datetime import date, datetime
from typing import Optional

from sqlalchemy import (
    REAL,
    UUID,
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class TitlesTable(Base):
    __tablename__ = "movies"
    __table_args__ = (
        Index(
            "ix_movies_title_trgm",
            "title",
            postgresql_using="gin",
            postgresql_ops={"title": "gin_trgm_ops"},
        ),
        Index(
            "ix_movies_original_title_trgm",
            "original_title",
            postgresql_using="gin",
            postgresql_ops={"original_title": "gin_trgm_ops"},
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True)
    imdb_id: Mapped[str] = mapped_column(Text, nullable=False, unique=True)

    title: Mapped[str] = mapped_column(Text, nullable=False)
    original_title: Mapped[str] = mapped_column(Text, nullable=False)
    overview: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    poster_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    backdrop_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_adult: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )
    budget: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    revenue: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    popularity: Mapped[Optional[float]] = mapped_column(REAL, nullable=True)
    vote_average: Mapped[Optional[float]] = mapped_column(REAL, nullable=True)
    vote_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    release_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    runtime: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )


class GenresTable(Base):
    __tablename__ = "genres"

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True)
    source_id: Mapped[str] = mapped_column(Text, nullable=False, unique=True)

    name: Mapped[str] = mapped_column(Text, nullable=False)


class TitleGenresTable(Base):
    __tablename__ = "movie_genres"

    movie_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("movies.id", ondelete="CASCADE"),
        primary_key=True,
    )
    genre_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("genres.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    )


class VideoSourcesTable(Base):
    __tablename__ = "movie_sources"
    __table_args__ = (
        CheckConstraint(
            "(imdb_id IS NOT NULL OR kp_id IS NOT NULL)",
            name="check_imdb_or_kp_id",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True)
    provider_movie_id: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    movie_id: Mapped[Optional[uuid.UUID]] = mapped_column(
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
