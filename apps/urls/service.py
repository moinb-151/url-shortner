import base62
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..users.models import User
from .models import Counter, Url
from .schema import LinkCreate


async def get_link_by_alias(db: AsyncSession, alias: str) -> Url | None:
    result = await db.execute(select(Url).where(Url.alias == alias))
    return result.scalar_one_or_none()


async def get_or_create_counter(db: AsyncSession):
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
