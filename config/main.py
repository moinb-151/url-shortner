from fastapi import FastAPI, HTTPException, status
from fastapi.responses import RedirectResponse

from apps.urls.routes import router as url_router
from apps.urls.service import get_link_by_alias
from apps.users.routes import router as user_router

from .session import SessionDep

app = FastAPI()

app.include_router(user_router)
app.include_router(url_router)


@app.get("/{alias}")
async def get_long_url(db: SessionDep, alias: str):
    url = await get_link_by_alias(db, alias)

    if not url:
        raise HTTPException(
            detail="Url not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    return RedirectResponse(
        url=url.long_url,
        status_code=status.HTTP_307_TEMPORARY_REDIRECT,
    )
