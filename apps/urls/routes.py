import uuid_utils.compat as uuid
from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from config.config import settings
from config.session import SessionDep

from ..users.dependancies import AuthUserDep, CurrentUserDep
from .schema import (
    AnalyticsOverview,
    LinkCreate,
    LinkResponse,
    PaginationMetaData,
    UrlListResponse,
    UrlResponse,
    UrlStatusUpdate,
    UrlUpdate,
)
from .service import (
    create_short_link,
    delete_url,
    get_analytics_overview,
    get_link_by_alias,
    get_user_url_detail,
    get_user_urls,
    update_url,
)

router = APIRouter(prefix="/urls", tags=["Urls"])


@router.post(
    "/short",
    status_code=status.HTTP_201_CREATED,
    response_model=LinkResponse,
)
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


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=UrlListResponse,
)
async def get_urls(
    db: SessionDep,
    auth_user: AuthUserDep,
    skip: int = 0,
    limit: int = 10,
):
    urls, total = await get_user_urls(db, auth_user, skip=skip, limit=limit)

    return {
        "items": [
            UrlResponse(
                id=url.id,
                long_url=url.long_url,
                alias=url.alias,
                is_active=url.is_active,
                clicks=url.clicks,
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


@router.get(
    "/{url_id}",
    status_code=status.HTTP_200_OK,
    response_model=UrlResponse,
)
async def get_url_detail(
    db: SessionDep,
    auth_user: AuthUserDep,
    url_id: uuid.UUID,
):
    url = await get_user_url_detail(db, url_id, auth_user.id)

    if url is None:
        raise HTTPException(
            detail="Url not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    return url


@router.patch(
    "/{url_id}",
    status_code=status.HTTP_200_OK,
    response_model=UrlResponse,
)
async def update_user_url(
    db: SessionDep,
    auth_user: AuthUserDep,
    url_id: uuid.UUID,
    url_data: UrlUpdate,
):
    update_data = url_data.model_dump(exclude_unset=True)

    if len(update_data) == 0:
        raise HTTPException(
            detail="No data provided for update.",
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        )

    if any(value is None for value in update_data.values()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Fields cannot be null.",
        )

    url = await get_user_url_detail(db, url_id, auth_user.id)

    if url is None:
        raise HTTPException(
            detail="Url not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    try:
        updated_url = await update_url(db, url, update_data)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This alias is already in use.",
        )

    return updated_url


@router.delete("/{url_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_url(
    db: SessionDep,
    auth_user: AuthUserDep,
    url_id: uuid.UUID,
):
    url = await get_user_url_detail(db, url_id, auth_user.id)

    if url is None:
        raise HTTPException(
            detail="Url not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    await delete_url(db, url)


@router.patch(
    "/{url_id}/status",
    status_code=status.HTTP_200_OK,
    response_model=UrlResponse,
)
async def update_url_status(
    db: SessionDep,
    auth_user: AuthUserDep,
    status_update: UrlStatusUpdate,
    url_id: uuid.UUID,
):
    url = await get_user_url_detail(db, url_id, auth_user.id)

    if url is None:
        raise HTTPException(
            detail="Url not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    updated_url = await update_url(db, url, status_update.model_dump())

    return updated_url


@router.get(
    "/analytics/overview",
    status_code=status.HTTP_200_OK,
    response_model=AnalyticsOverview,
)
async def get_user_analytics_overview(
    db: SessionDep,
    auth_user: AuthUserDep,
):
    overview = await get_analytics_overview(db, auth_user.id)
    return overview
