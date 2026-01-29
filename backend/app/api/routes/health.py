from fastapi import APIRouter, Depends
from datetime import datetime, UTC
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
import httpx

from app.db.database import get_db
from app.core.config import get_settings

router = APIRouter()


async def check_database(db: AsyncSession) -> str:
    try:
        await db.execute(text("SELECT 1"))
        return "ok"
    except Exception:
        return "error"


async def check_r2() -> str:
    settings = get_settings()
    if not settings.r2_endpoint_url:
        return "not_configured"
    try:
        # Just verify the endpoint is reachable
        async with httpx.AsyncClient() as client:
            await client.head(settings.r2_endpoint_url, timeout=5.0)
        return "ok"
    except Exception:
        return "error"


async def check_taxo_api() -> str:
    settings = get_settings()
    if not settings.taxo_api_url:
        return "not_configured"
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.taxo_api_url}/health",
                timeout=5.0,
            )
            return "ok" if response.status_code == 200 else "error"
    except Exception:
        return "error"


@router.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    db_status = await check_database(db)
    r2_status = await check_r2()
    taxo_status = await check_taxo_api()

    dependencies = {
        "database": db_status,
        "r2_storage": r2_status,
        "taxo_api": taxo_status,
    }

    all_ok = all(s in ("ok", "not_configured") for s in dependencies.values())

    return {
        "status": "healthy" if all_ok else "degraded",
        "version": "1.0.0",
        "dependencies": dependencies,
        "timestamp": datetime.now(UTC).isoformat(),
    }
