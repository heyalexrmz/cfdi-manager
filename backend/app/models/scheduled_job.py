from sqlalchemy import String, Text, LargeBinary
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime

from app.db.database import Base


class ScheduledJob(Base):
    """APScheduler job store table."""

    __tablename__ = "scheduled_jobs"

    id: Mapped[str] = mapped_column(String(191), primary_key=True)
    next_run_time: Mapped[float | None] = mapped_column(nullable=True, index=True)
    job_state: Mapped[bytes] = mapped_column(LargeBinary)
