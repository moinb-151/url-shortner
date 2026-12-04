from typing import Annotated

import uuid_utils.compat as uuid
from fastapi import APIRouter, HTTPException, Path, Query, status
from sqlalchemy.exc import IntegrityError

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

router = APIRouter(prefix="/urls", tags=["URL Management"])


@router.post(
    "/short",
    status_code=status.HTTP_201_CREATED,
    response_model=LinkResponse,
    summary="Create a short URL",
    description=(
        "Create a short link using a custom alias or an automatically generated "
        "one. Authentication is optional: when a valid bearer token is supplied, "
        "the link is associated with that user; otherwise it is created anonymously. "
        "Custom aliases must be 3–10 characters."
    ),
    openapi_extra={"security": [{}]},
    response_description="The generated short URL.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "A supplied bearer token is invalid or belongs to an inactive user.",
            "content": {
                "application/json": {
                    "example": {"detail": "Could not validate credentials."}
                }
            },
        },
        status.HTTP_409_CONFLICT: {
            "description": "The requested custom alias is already in use.",
            "content": {
                "application/json": {
                    "example": {"detail": "Alias already exists."}
                }
            },
        },
    },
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
    summary="List the authenticated user's URLs",
    description=(
        "Return a page of URLs owned by the authenticated user, along with "
        "pagination metadata. Requires a valid bearer access token."
    ),
    response_description="The URL page and pagination metadata.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Authentication is missing or the bearer token is invalid.",
            "content": {
                "application/json": {
                    "example": {"detail": "Could not validate credentials."}
                }
            },
        },
    },
)
async def get_urls(
    db: SessionDep,
    auth_user: AuthUserDep,
    skip: int = Query(
        default=0,
        description="Number of the user's URLs to skip before returning results.",
        examples=[0],
    ),
    limit: int = Query(
        default=10,
        description="Maximum number of URLs to return.",
        examples=[10],
    ),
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
    summary="Get URL details",
    description=(
        "Return details for a URL owned by the authenticated user. Requires a "
        "valid bearer access token."
    ),
    response_description="The requested URL details.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Authentication is missing or the bearer token is invalid.",
            "content": {
                "application/json": {
                    "example": {"detail": "Could not validate credentials."}
                }
            },
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "The URL does not exist or is not owned by the authenticated user.",
            "content": {
                "application/json": {
                    "example": {"detail": "Url not found."}
                }
            },
        },
    },
)
async def get_url_detail(
    db: SessionDep,
    auth_user: AuthUserDep,
    url_id: Annotated[
        uuid.UUID, Path(description="Unique identifier of the URL to retrieve.")
    ],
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
    summary="Update a URL",
    description=(
        "Update the long URL, alias, or both for a URL owned by the authenticated "
        "user. Include at least one non-null field. Requires a valid bearer access token."
    ),
    response_description="The updated URL details.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Authentication is missing or the bearer token is invalid.",
            "content": {
                "application/json": {
                    "example": {"detail": "Could not validate credentials."}
                }
            },
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "The URL does not exist or is not owned by the authenticated user.",
            "content": {
                "application/json": {
                    "example": {"detail": "Url not found."}
                }
            },
        },
        status.HTTP_409_CONFLICT: {
            "description": "The requested alias is already in use.",
            "content": {
                "application/json": {
                    "example": {"detail": "This alias is already in use."}
                }
            },
        },
    },
)
async def update_user_url(
    db: SessionDep,
    auth_user: AuthUserDep,
    url_id: Annotated[
        uuid.UUID, Path(description="Unique identifier of the URL to update.")
    ],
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


@router.delete(
    "/{url_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a URL",
    description=(
        "Permanently delete a URL owned by the authenticated user. Requires a "
        "valid bearer access token."
    ),
    response_description="The URL was deleted; no response body is returned.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Authentication is missing or the bearer token is invalid.",
            "content": {
                "application/json": {
                    "example": {"detail": "Could not validate credentials."}
                }
            },
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "The URL does not exist or is not owned by the authenticated user.",
            "content": {
                "application/json": {
                    "example": {"detail": "Url not found."}
                }
            },
        },
    },
)
async def delete_user_url(
    db: SessionDep,
    auth_user: AuthUserDep,
    url_id: Annotated[
        uuid.UUID, Path(description="Unique identifier of the URL to delete.")
    ],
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
    summary="Activate or deactivate a URL",
    description=(
        "Set the active state of a URL owned by the authenticated user. An inactive "
        "URL is not returned by the public short-link redirect. Requires a valid "
        "bearer access token."
    ),
    response_description="The URL with its updated active state.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Authentication is missing or the bearer token is invalid.",
            "content": {
                "application/json": {
                    "example": {"detail": "Could not validate credentials."}
                }
            },
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "The URL does not exist or is not owned by the authenticated user.",
            "content": {
                "application/json": {
                    "example": {"detail": "Url not found."}
                }
            },
        },
    },
)
async def update_url_status(
    db: SessionDep,
    auth_user: AuthUserDep,
    status_update: UrlStatusUpdate,
    url_id: Annotated[
        uuid.UUID, Path(description="Unique identifier of the URL to change.")
    ],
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
    summary="Get URL analytics overview",
    description=(
        "Return aggregate URL and click counts for the authenticated user. "
        "Requires a valid bearer access token."
    ),
    response_description="Counts of the user's URLs and their recorded clicks.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Authentication is missing or the bearer token is invalid.",
            "content": {
                "application/json": {
                    "example": {"detail": "Could not validate credentials."}
                }
            },
        },
    },
)
async def get_user_analytics_overview(
    db: SessionDep,
    auth_user: AuthUserDep,
):
    overview = await get_analytics_overview(db, auth_user.id)
    return overview
