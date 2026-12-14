from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from doctorz_common.db import db_session


async def check_db(sm: async_sessionmaker[AsyncSession]) -> bool:
    try:
        async with db_session(sm) as s:
            return bool((await s.execute(text("SELECT 1"))).scalar_one() == 1)
    except Exception:
        return False