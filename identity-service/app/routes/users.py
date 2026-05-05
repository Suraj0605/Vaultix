from fastapi import APIRouter, Depends, HTTPException, status
from app.dependencies.auth import get_current_user, require_admin
from app.services.user_service import get_all_users
from app.database import users_collection
from app.models.user import UserResponse, Role
from bson import ObjectId
from app.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    return UserResponse(
        id=str(current_user["_id"]),
        email=current_user["email"],
        full_name=current_user["full_name"],
        role=current_user["role"],
        is_active=current_user["is_active"]
    )

@router.get("/", response_model=list[UserResponse])
async def list_users(admin: dict = Depends(require_admin)):
    logger.info(f"Admin {str(admin['_id'])} requested user list")
    users = await get_all_users()
    return [
        UserResponse(
            id=str(u["_id"]),
            email=u["email"],
            full_name=u["full_name"],
            role=u["role"],
            is_active=u["is_active"]
        )
        for u in users
    ]

@router.patch("/{user_id}/role")
async def change_role(user_id: str, role: Role, admin: dict = Depends(require_admin)):
    logger.info(f"Admin {str(admin['_id'])} requested role change for user: {user_id}")
    result = await users_collection.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"role": role.value}}
    )
    if result.matched_count == 0:
        logger.warning(f"Role change failed - user not found: {user_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    logger.info(f"Role changed for user {user_id} to {role.value} by admin {str(admin['_id'])}")
    return {"message": f"Role updated to {role.value}"}

@router.delete("/{user_id}")
async def deactivate_user(user_id: str, admin: dict = Depends(require_admin)):
    logger.info(f"Admin {str(admin['_id'])} requested deactivation for user: {user_id}")
    result = await users_collection.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"is_active": False}}
    )
    if result.matched_count == 0:
        logger.warning(f"Deactivation failed - user not found: {user_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    logger.info(f"User {user_id} deactivated by admin {str(admin['_id'])}")
    return {"message": "User deactivated successfully"}

