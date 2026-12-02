from fastapi import APIRouter

from apps.urls.routes import router as urls_router
from apps.users.routes import router as users_router

router = APIRouter(prefix="/api/v1")
router.include_router(users_router)
router.include_router(urls_router)
