import base62
import uuid_utils.compat as uuid
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..users.models import User
from .models import Counter, Url
from .schema import LinkCreate


async def get_link_by_alias(db: AsyncSession, alias: str) -> Url | None:
    result = await db.execute(
        select(Url).where(
            Url.alias == alias,
            Url.is_active.is_(True),
        )
    )
    return result.scalar_one_or_none()


async def get_or_create_counter(db: AsyncSession) -> None:
    counter = await db.get(Counter, 1)

    if counter is None:
        counter = Counter(id=1, count=0)
        db.add(counter)
        await db.flush()


async def create_short_link(
    db: AsyncSession,
    link_data: LinkCreate,
    user: User | None,
) -> str:
    try:
        if link_data.alias:
            short_code = link_data.alias
        else:
            await get_or_create_counter(db)

            stmt = select(Counter).where(Counter.id == 1).with_for_update()

            result = await db.execute(stmt)
            counter = result.scalar_one()

            short_code = base62.encode(counter.count)
            counter.count += 1

        link = Url(
            user_id=user.id if user else None,
            long_url=str(link_data.long_url),
            alias=short_code,
        )

        db.add(link)
        await db.commit()

        return short_code

    except Exception:
        await db.rollback()
        raise


async def get_user_urls(
    db: AsyncSession,
    user: User,
    skip: int = 0,
    limit: int = 10,
):
    count_stmt = select(func.count()).select_from(Url).where(Url.user_id == user.id)
    total = await db.scalar(count_stmt)

    stmt = select(Url).where(Url.user_id == user.id).offset(skip).limit(limit)

    result = await db.execute(stmt)

    return result.scalars().all(), total


async def get_user_url_detail(
    db: AsyncSession, url_id: uuid.UUID, user_id: uuid.UUID
) -> Url | None:
    stmt = select(Url).where(Url.id == url_id, Url.user_id == user_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def update_url(db: AsyncSession, url: Url, update_data: dict) -> Url:
    for field, value in update_data.items():
        setattr(url, field, value)

    try:
        await db.commit()
        await db.refresh(url)
    except IntegrityError:
        await db.rollback()
        raise

    return url


async def delete_url(db: AsyncSession, url: Url) -> None:
    await db.delete(url)
    await db.commit()


async def get_analytics_overview(db: AsyncSession, user_id: uuid.UUID) -> dict:
    total_urls_stmt = (
        select(func.count()).select_from(Url).where(Url.user_id == user_id)
    )
    total_clicks_stmt = select(func.sum(Url.clicks)).where(Url.user_id == user_id)
    active_urls_stmt = (
        select(func.count())
        .select_from(Url)
        .where(Url.user_id == user_id, Url.is_active == True)
    )
    inactive_urls_stmt = (
        select(func.count())
        .select_from(Url)
        .where(Url.user_id == user_id, Url.is_active == False)
    )

    total_urls = await db.scalar(total_urls_stmt)
    total_clicks = await db.scalar(total_clicks_stmt) or 0
    active_urls = await db.scalar(active_urls_stmt)
    inactive_urls = await db.scalar(inactive_urls_stmt)

    return {
        "total_urls": total_urls,
        "total_clicks": total_clicks,
        "active_urls": active_urls,
        "inactive_urls": inactive_urls,
    }
