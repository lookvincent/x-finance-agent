from collections.abc import AsyncIterator

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture
async def db_session() -> AsyncIterator[AsyncSession]:
    from x_finance_agent.models.base import Base
    from x_finance_agent.models.digest import Digest
    from x_finance_agent.models.event import Event
    from x_finance_agent.models.filter_result import FilterResult
    from x_finance_agent.models.normalized_post import NormalizedPost
    from x_finance_agent.models.raw_comment import RawComment
    from x_finance_agent.models.raw_post import RawPost

    engine = create_async_engine(TEST_DATABASE_URL, future=True)
    async with engine.begin() as connection:
        await connection.run_sync(
            lambda sync_conn: Base.metadata.drop_all(
                sync_conn,
                tables=[
                    Digest.__table__,
                    Event.__table__,
                    FilterResult.__table__,
                    NormalizedPost.__table__,
                    RawComment.__table__,
                    RawPost.__table__,
                ],
            )
        )
        await connection.run_sync(
            lambda sync_conn: Base.metadata.create_all(
                sync_conn,
                tables=[
                    RawPost.__table__,
                    NormalizedPost.__table__,
                    RawComment.__table__,
                    FilterResult.__table__,
                    Event.__table__,
                    Digest.__table__,
                ],
            )
        )
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session
    await engine.dispose()
