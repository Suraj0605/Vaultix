from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import StreamingResponse
from app.dependencies.auth import get_current_user, require_admin
from app.services.file_service import upload_file, download_file, list_files, delete_file
from app.models.file import FileObject, FileUploadResponse
from app.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/files", tags=["Files"])

@router.post("/upload", response_model=FileUploadResponse)
async def upload(file: UploadFile = File(...), current_user: dict = Depends(get_current_user)):
    file_data = await file.read()
    logger.info(f"User {current_user['user_id']} uploading file: {file.filename}")
    return await upload_file(
        file_data=file_data,
        filename=file.filename,
        user_id=current_user["user_id"],
        content_type=file.content_type
    )

@router.get("/", response_model=list[FileObject])
async def list_user_files(current_user: dict = Depends(get_current_user)):
    logger.info(f"User {current_user['user_id']} requested file list")
    if current_user["role"] == "admin":
        return await list_files()
    return await list_files(user_id=current_user["user_id"])

@router.get("/download/{filename}")
async def download(filename: str, current_user: dict = Depends(get_current_user)):
    try:
        logger.info(f"User {current_user['user_id']} downloading file: {filename}")
        response = await download_file(
            filename=filename,
            user_id=current_user["user_id"]
        )
        return StreamingResponse(
            content=response,
            media_type="application/octet-stream",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception:
        logger.warning(f"File not found: {filename} for user {current_user['user_id']}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
@router.delete("/{filename}")
async def delete(filename: str, current_user: dict = Depends(get_current_user)):
    try:
        logger.info(f"User {current_user['user_id']} deleting file: {filename}")
        return await delete_file(
            filename=filename,
            user_id=current_user["user_id"]
        )
    except Exception:
        logger.warning(f"Delete failed - file not found: {filename} for user {current_user['user_id']}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    


