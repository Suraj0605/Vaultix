import httpx
from fastapi import HTTPException, status
from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)

async def verify_token(token: str) -> dict:
    logger.debug("Calling Identity Service to verify token")
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{settings.identity_service_url}/auth/verify",
            headers={"Authorization": f"Bearer {token}"}
        )
    if response.status_code != 200:
        logger.warning(f"Token verification failed - Identity Service returned: {response.status_code}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    logger.debug("Token verified successfully by Identity Service")
    return response.json()

