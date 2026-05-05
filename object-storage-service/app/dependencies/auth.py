from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from app.services.identity_client import verify_token
from app.logger import get_logger

logger = get_logger(__name__)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="http://127.0.0.1:8000/auth/login")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    logger.debug("Verifying token via Identity Service")
    user_data = await verify_token(token)
    logger.debug(f"User authenticated: {user_data.get('user_id')}")
    return user_data

async def require_admin(current_user: dict = Depends(get_current_user)):
    logger.warning(f"Admin access denied for user: {current_user.get('user_id')}")
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


