from app.minio_client import minio_client
from app.config import settings
from app.models.file import FileObject, FileUploadResponse
import io
from app.logger import get_logger

logger = get_logger(__name__)

async def upload_file(file_data: bytes, filename: str, user_id: str, content_type: str) -> FileUploadResponse:
    object_name = f"{user_id}/{filename}"
    file_stream = io.BytesIO(file_data)
    logger.debug(f"Uploading object to MinIO: {object_name}")
    minio_client.put_object(
        bucket_name=settings.minio_bucket_name,
        object_name=object_name,
        data=file_stream,
        length=len(file_data),
        content_type=content_type
    )
    logger.info(f"File uploaded successfully: {object_name}")
    return FileUploadResponse(
        message="File uploaded successfully",
        file_name=object_name,
        bucket=settings.minio_bucket_name,
        owner_id=user_id
    )

async def list_files(user_id: str = None) -> list[FileObject]:
    prefix = f"{user_id}/" if user_id else ""
    logger.debug(f"Listing objects from MinIO with prefix: '{prefix}'")
    objects = minio_client.list_objects(
        bucket_name=settings.minio_bucket_name,
        prefix=prefix,
        recursive=True
    )
    files = []
    for obj in objects:
        files.append(FileObject(
            file_name=obj.object_name,
            size=obj.size,
            last_modified=obj.last_modified,
            owner_id=obj.object_name.split("/")[0]
        ))
    return files

async def download_file(filename: str, user_id: str):
    object_name = f"{user_id}/{filename}"
    logger.debug(f"Fetching object from MinIO: {object_name}")
    response = minio_client.get_object(
        bucket_name=settings.minio_bucket_name,
        object_name=object_name
    )
    logger.info(f"File retrieved successfully: {object_name}")
    return response

async def delete_file(filename: str, user_id: str) -> dict:
    object_name = f"{user_id}/{filename}"
    logger.debug(f"Deleting object from MinIO: {object_name}")
    minio_client.remove_object(
        bucket_name=settings.minio_bucket_name,
        object_name=object_name
    )
    logger.info(f"File deleted successfully: {object_name}")
    return {"message": "File deleted successfully"}

 