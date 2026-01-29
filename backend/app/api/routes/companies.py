from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.models.company import Company
from app.schemas.company import (
    CompanyCreate,
    CompanyUpdate,
    CompanyCredentialsUpdate,
    CompanyResponse,
    CompanyListResponse,
)
from app.services.encryption import encrypt_ciec
from app.auth.clerk import get_current_user, require_manager, require_admin, ClerkUser

router = APIRouter()


@router.get("", response_model=CompanyListResponse)
async def list_companies(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: ClerkUser = Depends(get_current_user),
):
    """List all companies with pagination."""
    query = select(Company).where(Company.is_active == True)

    if search:
        query = query.where(
            (Company.name.ilike(f"%{search}%")) | (Company.rfc.ilike(f"%{search}%"))
        )

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Apply pagination
    query = query.offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(query)
    companies = result.scalars().all()

    return CompanyListResponse(
        companies=[CompanyResponse.model_validate(c) for c in companies],
        total=total or 0,
        page=page,
        per_page=per_page,
    )


@router.post("", response_model=CompanyResponse, status_code=status.HTTP_201_CREATED)
async def create_company(
    data: CompanyCreate,
    db: AsyncSession = Depends(get_db),
    user: ClerkUser = Depends(require_manager),
):
    """Create a new company."""
    # Check if RFC already exists
    existing = await db.scalar(select(Company).where(Company.rfc == data.rfc))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Company with this RFC already exists",
        )

    company = Company(
        name=data.name,
        rfc=data.rfc,
        ciec_encrypted=encrypt_ciec(data.ciec),
    )
    db.add(company)
    await db.commit()
    await db.refresh(company)

    return CompanyResponse.model_validate(company)


@router.get("/{company_id}", response_model=CompanyResponse)
async def get_company(
    company_id: int,
    db: AsyncSession = Depends(get_db),
    user: ClerkUser = Depends(get_current_user),
):
    """Get company by ID."""
    company = await db.get(Company, company_id)
    if not company or not company.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found",
        )

    return CompanyResponse.model_validate(company)


@router.put("/{company_id}", response_model=CompanyResponse)
async def update_company(
    company_id: int,
    data: CompanyUpdate,
    db: AsyncSession = Depends(get_db),
    user: ClerkUser = Depends(require_manager),
):
    """Update company details (name, RFC)."""
    company = await db.get(Company, company_id)
    if not company or not company.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found",
        )

    # Check RFC uniqueness if changing
    if data.rfc and data.rfc != company.rfc:
        existing = await db.scalar(select(Company).where(Company.rfc == data.rfc))
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Company with this RFC already exists",
            )
        company.rfc = data.rfc

    if data.name:
        company.name = data.name

    await db.commit()
    await db.refresh(company)

    return CompanyResponse.model_validate(company)


@router.put("/{company_id}/credentials", response_model=CompanyResponse)
async def update_credentials(
    company_id: int,
    data: CompanyCredentialsUpdate,
    db: AsyncSession = Depends(get_db),
    user: ClerkUser = Depends(require_admin),
):
    """Update company CIEC credentials."""
    company = await db.get(Company, company_id)
    if not company or not company.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found",
        )

    company.ciec_encrypted = encrypt_ciec(data.ciec)
    await db.commit()
    await db.refresh(company)

    return CompanyResponse.model_validate(company)


@router.delete("/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_company(
    company_id: int,
    db: AsyncSession = Depends(get_db),
    user: ClerkUser = Depends(require_admin),
):
    """Soft delete a company."""
    company = await db.get(Company, company_id)
    if not company or not company.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found",
        )

    company.is_active = False
    await db.commit()
