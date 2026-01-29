from sqlalchemy import String, Text, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime

from app.db.database import Base
from app.models.mixins import TimestampMixin


class Company(Base, TimestampMixin):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    rfc: Mapped[str] = mapped_column(String(13), unique=True, index=True)
    ciec_encrypted: Mapped[str] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    schedule_config: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # Relationships
    taxo_jobs: Mapped[list["TaxoJob"]] = relationship(back_populates="company", cascade="all, delete-orphan")
    invoices: Mapped[list["Invoice"]] = relationship(back_populates="company", cascade="all, delete-orphan")
