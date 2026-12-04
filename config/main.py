from fastapi import FastAPI, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy import Update
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from apps.api.v1.router import router as api_v1_router
from apps.urls.models import Url
from apps.urls.service import get_link_by_alias
from config.config import settings

from .session import SessionDep

app = FastAPI(
    title="URL Shortener",
    description="A simple and secure URL shortening service that converts long URLs into short, shareable links.",
    version="0.1.0",
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_v1_router)


@app.get("/health")
async def get_health():
    return {"status": "ok"}


@app.get("/{alias}")
async def get_long_url(db: SessionDep, alias: str):
    url = await get_link_by_alias(db, alias)

    if not url:
        raise HTTPException(
            detail="Url not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    await db.execute(Update(Url).where(Url.id == url.id).values(clicks=Url.clicks + 1))

    await db.commit()

    return RedirectResponse(
        url=url.long_url,
        status_code=status.HTTP_307_TEMPORARY_REDIRECT,
    )
