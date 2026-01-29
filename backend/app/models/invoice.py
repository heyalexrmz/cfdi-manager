from sqlalchemy import String, Integer, ForeignKey, Text, Numeric, Date, Enum as SQLEnum, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, date
from decimal import Decimal
import enum

from app.db.database import Base
from app.models.mixins import TimestampMixin


class InvoiceType(str, enum.Enum):
    INGRESO = "I"
    EGRESO = "E"
    TRASLADO = "T"
    NOMINA = "N"
    PAGO = "P"


class InvoiceDirection(str, enum.Enum):
    EMITIDOS = "emitidos"
    RECIBIDOS = "recibidos"


class ValidationStatus(str, enum.Enum):
    PENDING = "pending"
    VALID = "valid"
    INVALID = "invalid"
    CANCELLED = "cancelled"


class Invoice(Base, TimestampMixin):
    __tablename__ = "invoices"
    __table_args__ = (
        Index("ix_invoices_company_date", "company_id", "invoice_date"),
        Index("ix_invoices_company_direction", "company_id", "direction"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)
    uuid: Mapped[str] = mapped_column(String(36), unique=True, index=True)
    taxo_reference: Mapped[str] = mapped_column(String(100), index=True)

    # Invoice data
    invoice_type: Mapped[InvoiceType] = mapped_column(SQLEnum(InvoiceType))
    direction: Mapped[InvoiceDirection] = mapped_column(SQLEnum(InvoiceDirection))
    invoice_date: Mapped[date] = mapped_column(Date, index=True)
    issuer_rfc: Mapped[str] = mapped_column(String(13), index=True)
    issuer_name: Mapped[str] = mapped_column(String(255))
    receiver_rfc: Mapped[str] = mapped_column(String(13), index=True)
    receiver_name: Mapped[str] = mapped_column(String(255))

    # Amounts
    subtotal: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    total: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    currency: Mapped[str] = mapped_column(String(3), default="MXN")

    # Validation
    validation_status: Mapped[ValidationStatus] = mapped_column(
        SQLEnum(ValidationStatus), default=ValidationStatus.PENDING
    )
    sat_validation_date: Mapped[datetime | None] = mapped_column(nullable=True)
    cancellation_date: Mapped[datetime | None] = mapped_column(nullable=True)

    # Storage
    xml_path: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Relationships
    company: Mapped["Company"] = relationship(back_populates="invoices")
    versions: Mapped[list["InvoiceVersion"]] = relationship(back_populates="invoice", cascade="all, delete-orphan")
