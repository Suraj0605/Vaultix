from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm
from app.models.user import UserCreate, UserResponse, TokenResponse
from app.services.auth_service import hash_password, verify_password, create_access_token
from app.database import users_collection
from app.dependencies.auth import get_current_user
from bson import ObjectId
from app.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register", response_model=UserResponse)
async def register(user_data: UserCreate):
    existing = await users_collection.find_one({"email": user_data.email})
    if existing:
        logger.warning(f"Registration attempt with existing email: {user_data.email}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    user_doc = {
        "email": user_data.email,
        "full_name": user_data.full_name,
        "hashed_password": hash_password(user_data.password),
        "role": "user",
        "is_active": True
    }
    result = await users_collection.insert_one(user_doc)
    user_doc["id"] = str(result.inserted_id)
    logger.info(f"New user registered: {user_data.email}")
    return UserResponse(**user_doc)

@router.post("/login", response_model=TokenResponse)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = await users_collection.find_one({"email": form_data.username})
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        logger.warning(f"Failed login attempt for: {form_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    if not user.get("is_active"):
        logger.warning(f"Attempt to login with deactivated account: {user['email']}")       
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated"
        )
    token = create_access_token({"sub": str(user["_id"]), "role": user["role"]})
    logger.info(f"User logged in: {form_data.username}")
    return TokenResponse(access_token=token)

@router.get("/verify")
async def verify_token(current_user: dict = Depends(get_current_user)):
    logger.info(f"Token verified for user: {str(current_user['_id'])}")
    return {
        "user_id": str(current_user["_id"]),
        "role": current_user["role"],
        "is_active": current_user["is_active"]
    }

