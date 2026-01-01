from fastapi import APIRouter
from app.api.v1.endpoints import meetings, qa

api_router = APIRouter()

api_router.include_router(meetings.router, prefix="/meetings", tags=["meetings"])
api_router.include_router(qa.router, prefix="/qa", tags=["qa"])

__all__ = ["api_router"]
