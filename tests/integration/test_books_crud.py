import pytest

from library_catalog.domain.exceptions import OpenLibraryException


@pytest.mark.asyncio
async def test_create_book_when_openlibrary_returns_invalid_json(
    client,
    openlibrary_mock,
):
    openlibrary_mock.enrich.side_effect = OpenLibraryException("Invalid JSON")

    response = await client.post(
        "/api/v1/books/",
        json={
            "title": "Clean Code",
            "author": "Robert C. Martin",
            "year": 2008,
            "genre": "Programming",
            "pages": 464,
        },
    )

    assert response.status_code == 201
    assert response.json()["extra"] is None


@pytest.mark.asyncio
async def test_book_crud_lifecycle(client):
    # CREATE: создаём книгу.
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

    # READ: получаем созданную книгу.
    get_response = await client.get(f"/api/v1/books/{book_id}")

    assert get_response.status_code == 200
    assert get_response.json()["title"] == "Clean Code"

    # UPDATE: изменяем количество страниц.
    patch_response = await client.patch(
        f"/api/v1/books/{book_id}",
        json={"pages": 500},
    )

    assert patch_response.status_code == 200
    assert patch_response.json()["pages"] == 500

    # DELETE: удаляем книгу.
    delete_response = await client.delete(f"/api/v1/books/{book_id}")

    assert delete_response.status_code == 204

    # Проверяем, что книга действительно удалена.
    get_deleted_response = await client.get(f"/api/v1/books/{book_id}")

    assert get_deleted_response.status_code == 404


@pytest.mark.asyncio
async def test_create_book_with_maximum_pages(client):
    response = await client.post(
        "/api/v1/books/",
        json={
            "title": "Maximum Pages Book",
            "author": "Test Author",
            "year": 2020,
            "genre": "Testing",
            "pages": 2147483647,
        },
    )

    assert response.status_code == 201
    assert response.json()["pages"] == 2147483647


@pytest.mark.asyncio
async def test_create_book_rejects_pages_above_integer_limit(client):
    response = await client.post(
        "/api/v1/books/",
        json={
            "title": "Invalid Pages Book",
            "author": "Test Author",
            "year": 2020,
            "genre": "Testing",
            "pages": 2147483648,
        },
    )

    assert response.status_code == 422
