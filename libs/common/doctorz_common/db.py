from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


def make_engine(url: str, *, schema: str, app_name: str) -> AsyncEngine:
    return create_async_engine(
        url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=5,
        connect_args={
            "server_settings": {
                "search_path": f"{schema},public",
                "application_name": app_name,
            }
        },
    )


def make_sessionmaker(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)

@asynccontextmanager
async def db_session(
    sm: async_sessionmaker[AsyncSession],
    org_id: str | None = None,
) -> AsyncIterator[AsyncSession]:
    """One transaction. If org_id is given, RLS sees it via app.org_id (transaction-local)."""
    async with sm() as session, session.begin():
        if org_id is not None:
            await session.execute(
                text("SELECT set_config('app.org_id', :org, true)"),
                {"org": str(UUID(org_id))},
            )
        yield session