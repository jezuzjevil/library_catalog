import pytest


@pytest.mark.asyncio
async def test_create_book_rejects_invalid_isbn(client):
    response = await client.post(
        "/api/v1/books/",
        json={
            "title": "Clean Code",
            "author": "Robert C. Martin",
            "year": 2008,
            "genre": "Programming",
            "pages": 464,
            "isbn": "12345",
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_patch_rejects_invalid_isbn(client):
    create_response = await client.post(
        "/api/v1/books/",
        json={
            "title": "Clean Code",
            "author": "Robert C. Martin",
            "year": 2008,
            "genre": "Programming",
            "pages": 464,
        },
    )

    assert create_response.status_code == 201

    book_id = create_response.json()["book_id"]

    patch_response = await client.patch(
        f"/api/v1/books/{book_id}",
        json={"isbn": "12345"},
    )

    assert patch_response.status_code == 422


@pytest.mark.asyncio
async def test_create_book_normalizes_isbn(client):
    response = await client.post(
        "/api/v1/books/",
        json={
            "title": "Clean Code",
            "author": "Robert C. Martin",
            "year": 2008,
            "genre": "Programming",
            "pages": 464,
            "isbn": "978-0-13-235088-4",
        },
    )

    assert response.status_code == 201
    assert response.json()["isbn"] == "9780132350884"


@pytest.mark.asyncio
async def test_create_book_rejects_duplicate_isbn_with_different_format(client):
    first_response = await client.post(
        "/api/v1/books/",
        json={
            "title": "Clean Code",
            "author": "Robert C. Martin",
            "year": 2008,
            "genre": "Programming",
            "pages": 464,
            "isbn": "9780132350884",
        },
    )

    assert first_response.status_code == 201

    second_response = await client.post(
        "/api/v1/books/",
        json={
            "title": "Clean Code Second Edition",
            "author": "Robert C. Martin",
            "year": 2008,
            "genre": "Programming",
            "pages": 464,
            "isbn": "978-0-13-235088-4",
        },
    )

    assert second_response.status_code == 409
