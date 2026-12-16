from fastapi import FastAPI

from app.core.config import settings
from app.routers.auth import router as auth_router
from app.routers.expenses import router as expenses_router

app = FastAPI(title=settings.app_name, version="1.0.0")

app.include_router(auth_router, prefix="/api/v1")
app.include_router(expenses_router, prefix="/api/v1")


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}
