from fastapi import FastAPI
from app.routes import auth, users

app = FastAPI(
    title="Identity Service",
    version="1.0.0",
    description="Handles authentication, authorization, and user management"
)

app.include_router(auth.router)
app.include_router(users.router)

@app.get("/health")
async def health():
    return {"status": "ok", "service": "identity-service"}