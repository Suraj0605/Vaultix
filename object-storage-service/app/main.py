from fastapi import FastAPI
from app.routes import files

app = FastAPI(
    title="Object Storage Service",
    version="1.0.0",
    description="Handles file upload, download, listing, and deletion via MinIO"
)

app.include_router(files.router)

@app.get("/health")
async def health():
    return {"status": "ok", "service": "object-storage-service"}