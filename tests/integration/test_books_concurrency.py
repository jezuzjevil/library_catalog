import asyncio

import pytest


@pytest.mark.asyncio
async def test_concurrent_creation_with_same_isbn_returns_conflict(
    client,
    openlibrary_mock,
):
    calls = 0
    both_requests_reached_enrichment = asyncio.Event()

    async def synchronized_enrich(*args, **kwargs):
        nonlocal calls
        calls += 1

        if calls == 2:
            both_requests_reached_enrichment.set()

        await asyncio.wait_for(
            both_requests_reached_enrichment.wait(),
            timeout=5,
        )

    openlibrary_mock.enrich.side_effect = synchronized_enrich

    book_data = {
        "title": "Clean Code",
        "author": "Robert C. Martin",
        "year": 2008,
        "genre": "Programming",
        "pages": 464,
        "isbn": "9780132350884",
    }

    first_response, second_response = await asyncio.gather(
        client.post("/api/v1/books/", json=book_data),
        client.post("/api/v1/books/", json=book_data),
    )

    status_codes = sorted([first_response.status_code, second_response.status_code])

    assert status_codes == [201, 409]

    list_response = await client.get("/api/v1/books/")

    assert list_response.status_code == 200
    assert list_response.json()["total"] == 1
