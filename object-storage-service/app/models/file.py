from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class FileObject(BaseModel):
    file_name: str
    size: int
    last_modified: Optional[datetime] = None
    owner_id: str

class FileUploadResponse(BaseModel):
    message: str
    file_name: str
    bucket: str
    owner_id: str