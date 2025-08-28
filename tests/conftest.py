import asyncio
import os
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import settings
from app.db.base import Base
from app.db.session import get_session
from app.main import app

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session", autouse=True)
def test_db_url():
    url = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/tickets_test")
    return url

@pytest.fixture(scope="session")
async def engine(test_db_url):
    engine = create_async_engine(test_db_url, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()

@pytest.fixture
async def session_override(engine):
    TestingSessionLocal = async_sessionmaker(engine, expire_on_commit=False)
    async def override():
        async with TestingSessionLocal() as session:
            yield session
    app.dependency_overrides[get_session] = override
    yield
    app.dependency_overrides.clear()

@pytest.fixture
async def client(session_override):
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
