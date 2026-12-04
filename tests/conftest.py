import os
from collections.abc import AsyncGenerator
from unittest.mock import AsyncMock

import pytest
from dotenv import load_dotenv
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from library_catalog.api.dependencies import (
    get_db,
    get_openlibrary_client,
)
from library_catalog.data.models.book import Book
from library_catalog.main import app

load_dotenv()

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError("TEST_DATABASE_URL environment variable is not set")


@pytest.fixture
async def test_engine():
    """Создать отдельный движок для тестовой PostgreSQL."""
    engine = create_async_engine(TEST_DATABASE_URL)

    yield engine

    await engine.dispose()


@pytest.fixture
async def test_session_factory(test_engine):
    """Создать фабрику тестовых асинхронных сессий."""
    return async_sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )


@pytest.fixture
def openlibrary_mock():
    """Создать mock-клиент OpenLibrary."""
    mock = AsyncMock()
    mock.enrich.return_value = None

    return mock


@pytest.fixture
async def client(
    test_session_factory,
    openlibrary_mock,
) -> AsyncGenerator[AsyncClient, None]:
    """Создать HTTP-клиент с подключением к тестовой БД."""

    # Очищаем тестовую таблицу перед каждым API-тестом.
    async with test_session_factory() as session:
        await session.execute(delete(Book))
        await session.commit()

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        async with test_session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_openlibrary_client] = lambda: openlibrary_mock

    try:
        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
        app.dependency_overrides.pop(get_openlibrary_client, None)
