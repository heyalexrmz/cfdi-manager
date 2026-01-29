import re
from pydantic import BaseModel, field_validator
from datetime import datetime


RFC_PATTERN = re.compile(r"^[A-ZÑ&]{3,4}[0-9]{6}[A-Z0-9]{3}$")


class CompanyBase(BaseModel):
    name: str
    rfc: str

    @field_validator("rfc")
    @classmethod
    def validate_rfc(cls, v: str) -> str:
        v = v.upper().strip()
        if not RFC_PATTERN.match(v):
            raise ValueError("Invalid RFC format")
        return v


class CompanyCreate(CompanyBase):
    ciec: str


class CompanyUpdate(BaseModel):
    name: str | None = None
    rfc: str | None = None

    @field_validator("rfc")
    @classmethod
    def validate_rfc(cls, v: str | None) -> str | None:
        if v is None:
            return v
        v = v.upper().strip()
        if not RFC_PATTERN.match(v):
            raise ValueError("Invalid RFC format")
        return v


class CompanyCredentialsUpdate(BaseModel):
    ciec: str


class CompanyResponse(CompanyBase):
    id: int
    is_active: bool
    schedule_config: dict | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CompanyListResponse(BaseModel):
    companies: list[CompanyResponse]
    total: int
    page: int
    per_page: int
