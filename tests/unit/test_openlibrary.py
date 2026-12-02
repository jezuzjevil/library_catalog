import json
from unittest.mock import AsyncMock

import pytest

from library_catalog.domain.exceptions import OpenLibraryException
from library_catalog.external.openlibrary.client import OpenLibraryClient


@pytest.mark.asyncio
async def test_search_by_isbn_handles_invalid_json(monkeypatch):
    client = OpenLibraryClient()

    invalid_json_error = json.JSONDecodeError(
        "Invalid JSON",
        "invalid",
        0,
    )

    monkeypatch.setattr(
        client,
        "_get",
        AsyncMock(side_effect=invalid_json_error),
    )

    try:
        with pytest.raises(OpenLibraryException):
            await client.search_by_isbn("9780132350884")
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_search_by_title_author_handles_invalid_json(monkeypatch):
    client = OpenLibraryClient()

    invalid_json_error = json.JSONDecodeError(
        "Invalid JSON",
        "invalid",
        0,
    )

    monkeypatch.setattr(
        client,
        "_get",
        AsyncMock(side_effect=invalid_json_error),
    )

    try:
        with pytest.raises(OpenLibraryException):
            await client.search_by_title_author(
                title="Clean Code",
                author="Robert C. Martin",
            )
    finally:
        await client.close()
