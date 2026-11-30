from fastapi import APIRouter, HTTPException, status

from config.config import settings
from config.session import SessionDep

from ..users.dependancies import CurrentUserDep
from .schema import LinkCreate, LinkResponse
from .service import create_short_link, get_link_by_alias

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
