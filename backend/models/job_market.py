from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from backend.database.connection import Base

# One row per scraper run for one career. The unique constraint stops the same run being loaded twice.
class JobMarketRunModel(Base):
    __tablename__ = "job_market_runs"
    __table_args__ = (UniqueConstraint("career_goal", "source", "started_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    career_goal: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    source: Mapped[str] = mapped_column(String(30), nullable=False)
    search_terms: Mapped[str] = mapped_column(String(255), nullable=False)
    location: Mapped[str] = mapped_column(String(50), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    postings_collected: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    entry_postings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    mid_postings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    senior_postings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    unknown_postings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    skill_dictionary_version: Mapped[Optional[str]] = mapped_column(String(30))

# Number of postings at one seniority level that mention one dictionary skill in one run.
class JobMarketSkillDemandModel(Base):
    __tablename__ = "job_market_skill_demand"

    run_id: Mapped[int] = mapped_column(Integer, ForeignKey("job_market_runs.id"), primary_key=True)
    skill_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    seniority: Mapped[str] = mapped_column(String(20), primary_key=True)
    posting_count: Mapped[int] = mapped_column(Integer, nullable=False)
