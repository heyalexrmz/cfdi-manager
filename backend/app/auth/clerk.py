import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from pydantic import BaseModel
from functools import lru_cache

from app.core.config import get_settings

security = HTTPBearer()


class ClerkUser(BaseModel):
    user_id: str
    email: str | None = None
    role: str = "viewer"


@lru_cache(maxsize=1)
def _get_jwks():
    """Fetch Clerk JWKS (cached)."""
    settings = get_settings()
    # Clerk frontend API host from publishable key
    pk = settings.clerk_publishable_key
    if pk.startswith("pk_test_"):
        frontend_api = pk.replace("pk_test_", "").rstrip("$")
    elif pk.startswith("pk_live_"):
        frontend_api = pk.replace("pk_live_", "").rstrip("$")
    else:
        raise ValueError("Invalid Clerk publishable key format")

    jwks_url = f"https://{frontend_api}/.well-known/jwks.json"
    response = httpx.get(jwks_url)
    response.raise_for_status()
    return response.json()


def _verify_token(token: str) -> dict:
    """Verify Clerk JWT token."""
    try:
        jwks = _get_jwks()
        unverified_header = jwt.get_unverified_header(token)

        rsa_key = None
        for key in jwks.get("keys", []):
            if key.get("kid") == unverified_header.get("kid"):
                rsa_key = key
                break

        if not rsa_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Unable to find appropriate key",
            )

        payload = jwt.decode(
            token,
            rsa_key,
            algorithms=["RS256"],
            options={"verify_aud": False},
        )

        return payload

    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> ClerkUser:
    """Get current authenticated user from Clerk JWT."""
    payload = _verify_token(credentials.credentials)

    # Extract user info from Clerk JWT
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: missing subject",
        )

    # Get role from public metadata
    metadata = payload.get("public_metadata", {})
    role = metadata.get("role", "viewer")

    return ClerkUser(
        user_id=user_id,
        email=payload.get("email"),
        role=role,
    )


def require_role(allowed_roles: list[str]):
    """Dependency to require specific roles."""

    async def role_checker(user: ClerkUser = Depends(get_current_user)) -> ClerkUser:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return user

    return role_checker


# Pre-configured role dependencies
require_admin = require_role(["admin"])
require_manager = require_role(["admin", "manager"])
require_viewer = require_role(["admin", "manager", "viewer"])
