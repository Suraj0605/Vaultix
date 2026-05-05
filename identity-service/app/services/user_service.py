from app.database import users_collection
from bson import ObjectId
from app.logger import get_logger

logger = get_logger(__name__)

async def get_user_by_email(email: str):
    logger.debug(f"Querying user by email: {email}")
    return await users_collection.find_one({"email": email})

async def get_user_by_id(user_id: str):
    logger.debug(f"Querying user by ID: {user_id}")
    return await users_collection.find_one({"_id": ObjectId(user_id)})

async def get_all_users(limit: int = 100):
    logger.debug(f"Fetching all users with limit: {limit}")
    return await users_collection.find().to_list(length=limit)

