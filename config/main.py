from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, status
from fastapi.responses import RedirectResponse
from sqlalchemy import update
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


@app.get(
    "/health",
    tags=["Health"],
    summary="Check service health",
    description="Return a simple status indicating that the HTTP service is responding.",
    response_description="The current health status.",
)
async def get_health():
    return {"status": "ok"}


@app.get(
    "/{alias}",
    status_code=status.HTTP_307_TEMPORARY_REDIRECT,
    tags=["Redirection"],
    summary="Redirect a short URL",
    description=(
        "Resolve an active public short-code and redirect to its destination. "
        "This public endpoint does not require authentication. A successful lookup "
        "returns HTTP 307 Temporary Redirect; unknown or inactive aliases return 404."
    ),
    response_description=(
        "The handler returns a temporary redirect (HTTP 307) to the destination URL."
    ),
    responses={
        status.HTTP_307_TEMPORARY_REDIRECT: {
            "description": "The short code was found; follow the Location header.",
            "headers": {
                "Location": {
                    "description": "The destination URL.",
                    "schema": {"type": "string", "format": "uri"},
                }
            },
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "No active URL matches this alias.",
            "content": {
                "application/json": {
                    "example": {"detail": "Url not found."}
                }
            },
        },
    },
)
async def get_long_url(
    db: SessionDep,
    alias: Annotated[
        str, Path(description="Public short code to resolve.", examples=["pyjobs"])
    ],
):
    url = await get_link_by_alias(db, alias)

    if not url:
        raise HTTPException(
            detail="Url not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    await db.execute(update(Url).where(Url.id == url.id).values(clicks=Url.clicks + 1))

    await db.commit()

    return RedirectResponse(
        url=url.long_url,
        status_code=status.HTTP_307_TEMPORARY_REDIRECT,
    )
