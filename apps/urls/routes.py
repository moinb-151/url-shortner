from fastapi import APIRouter, HTTPException, status

from config.config import settings
from config.session import SessionDep

from ..users.dependancies import AuthUserDep, CurrentUserDep
from .schema import (
    LinkCreate,
    LinkResponse,
    PaginationMetaData,
    UrlListResponse,
    UrlResponse,
)
from .service import create_short_link, get_link_by_alias, get_user_urls

router = APIRouter(prefix="/urls", tags=["Urls"])


@router.post("/short", status_code=status.HTTP_201_CREATED, response_model=LinkResponse)
async def create_short_url(
    db: SessionDep,
    current_user: CurrentUserDep,
    link_data: LinkCreate,
):
    if link_data.alias:
        existing_alias = await get_link_by_alias(db, link_data.alias)

        if existing_alias:
            raise HTTPException(
                detail="Alias already exists.",
                status_code=status.HTTP_409_CONFLICT,
            )

    short_code = await create_short_link(db, link_data, current_user)
    short_url = f"{settings.BASE_URL}/{short_code}"

    return {"short_url": short_url}


@router.get("", status_code=status.HTTP_200_OK, response_model=UrlListResponse)
async def get_urls(
    db: SessionDep, auth_user: AuthUserDep, skip: int = 0, limit: int = 10
):
    urls, total = await get_user_urls(db, auth_user, skip=skip, limit=limit)

    return {
        "items": [
            UrlResponse(
                id=url.id,
                long_url=url.long_url,
                alias=url.alias,
                is_active=url.is_active,
                created_at=url.created_at,
                updated_at=url.updated_at,
            )
            for url in urls
        ],
        "pagination": PaginationMetaData(
            total=total,
            skip=skip,
            limit=limit,
            has_more=skip + limit < total,
        ),
    }
