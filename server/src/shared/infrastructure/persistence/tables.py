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
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class TitlesTable(Base):
    __tablename__ = "titles"
    __table_args__ = (
        Index(
            "ix_titles_name_trgm",
            "name",
            postgresql_using="gin",
            postgresql_ops={"name": "gin_trgm_ops"},
        ),
        Index(
            "ix_titles_original_name_trgm",
            "original_name",
            postgresql_using="gin",
            postgresql_ops={"original_name": "gin_trgm_ops"},
        ),
        CheckConstraint(
            "title_type IN ('MOVIE', 'TV_SERIES')", name="ck_titles_title_type"
        ),
        CheckConstraint("status IN ('RUNNING', 'COMPLETED')", name="ck_titles_status"),
        UniqueConstraint("title_type", "tmdb_id", name="uq_titles_type_tmdb_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True)
    imdb_id: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    tmdb_id: Mapped[int] = mapped_column(Integer, nullable=False, unique=False)

    title_type: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    original_name: Mapped[str] = mapped_column(Text, nullable=False)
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
    status: Mapped[str] = mapped_column(Text, nullable=False)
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
    __tablename__ = "title_genres"

    title_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("titles.id", ondelete="CASCADE"),
        primary_key=True,
    )
    genre_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("genres.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    )


class VideoSourcesTable(Base):
    __tablename__ = "video_sources"
    __table_args__ = (
        UniqueConstraint(
            "external_id",
            "season_number",
            "episode_number",
            name="uq_video_sources_key",
            postgresql_nulls_not_distinct=True,
        ),
        CheckConstraint(
            "(season_number IS NULL) = (episode_number IS NULL)",
            name="ck_video_sources_position_pair",
        ),
        CheckConstraint(
            "season_number >= 0 AND episode_number >= 0",
            name="ck_video_sources_position_non_negative",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True)
    external_id: Mapped[str] = mapped_column(Text, nullable=False)
    title_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("titles.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )

    imdb_id: Mapped[str] = mapped_column(Text, nullable=False)
    season_number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    episode_number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    translation_title: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    iframe_url: Mapped[str] = mapped_column(Text, nullable=False)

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


class SeasonsTable(Base):
    __tablename__ = "seasons"
    __table_args__ = (
        UniqueConstraint("title_id", "season_number", name="uq_seasons_title_number"),
        CheckConstraint("season_number >= 0", name="ck_seasons_number_non_negative"),
        CheckConstraint("status IN ('FETCHED', 'NOT_FOUND')", name="ck_seasons_status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True)
    title_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("titles.id", ondelete="CASCADE"),
        nullable=False,
    )
    season_number: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False)

    name: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    overview: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    poster_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    air_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class EpisodesTable(Base):
    __tablename__ = "episodes"
    __table_args__ = (
        CheckConstraint("episode_number >= 0", name="ck_episodes_number_non_negative"),
        CheckConstraint("runtime >= 0", name="ck_episodes_runtime_non_negative"),
    )

    season_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("seasons.id", ondelete="CASCADE"),
        primary_key=True,
    )
    episode_number: Mapped[int] = mapped_column(Integer, primary_key=True)

    name: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    overview: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    still_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    air_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    runtime: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
