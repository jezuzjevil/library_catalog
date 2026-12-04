import pytest


@pytest.mark.asyncio
async def test_patch_rejects_null_required_field(client):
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
        json={"title": None},
    )

    assert patch_response.status_code == 422

    get_response = await client.get(f"/api/v1/books/{book_id}")

    assert get_response.status_code == 200
    assert get_response.json()["title"] == "Clean Code"


@pytest.mark.asyncio
async def test_patch_allows_null_description(client):
    create_response = await client.post(
        "/api/v1/books/",
        json={
            "title": "Clean Code",
            "author": "Robert C. Martin",
            "year": 2008,
            "genre": "Programming",
            "pages": 464,
            "description": "A book about clean code.",
        },
    )

    assert create_response.status_code == 201

    book_id = create_response.json()["book_id"]

    patch_response = await client.patch(
        f"/api/v1/books/{book_id}",
        json={"description": None},
    )

    assert patch_response.status_code == 200
    assert patch_response.json()["description"] is None


@pytest.mark.asyncio
async def test_patch_allows_null_isbn(client):
    create_response = await client.post(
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

    assert create_response.status_code == 201

    book_id = create_response.json()["book_id"]

    patch_response = await client.patch(
        f"/api/v1/books/{book_id}",
        json={"isbn": None},
    )

    assert patch_response.status_code == 200
    assert patch_response.json()["isbn"] is None


@pytest.mark.asyncio
async def test_patch_book_with_maximum_pages(client):
    create_response = await client.post(
        "/api/v1/books/",
        json={
            "title": "Maximum Pages Book",
            "author": "Test Author",
            "year": 2020,
            "genre": "Testing",
            "pages": 100,
        },
    )

    assert create_response.status_code == 201

    book_id = create_response.json()["book_id"]

    patch_response = await client.patch(
        f"/api/v1/books/{book_id}",
        json={"pages": 2147483647},
    )

    assert patch_response.status_code == 200
    assert patch_response.json()["pages"] == 2147483647


@pytest.mark.asyncio
async def test_patch_rejects_pages_above_integer_limit(client):
    create_response = await client.post(
        "/api/v1/books/",
        json={
            "title": "Invalid Pages Book",
            "author": "Test Author",
            "year": 2020,
            "genre": "Testing",
            "pages": 100,
        },
    )

    assert create_response.status_code == 201

    book_id = create_response.json()["book_id"]

    patch_response = await client.patch(
        f"/api/v1/books/{book_id}",
        json={"pages": 2147483648},
    )

    assert patch_response.status_code == 422


@pytest.mark.asyncio
async def test_patch_book_with_maximum_description_length(client):
    create_response = await client.post(
        "/api/v1/books/",
        json={
            "title": "Description Test Book",
            "author": "Test Author",
            "year": 2020,
            "genre": "Testing",
            "pages": 100,
        },
    )

    assert create_response.status_code == 201

    book_id = create_response.json()["book_id"]
    description = "A" * 5000

    patch_response = await client.patch(
        f"/api/v1/books/{book_id}",
        json={"description": description},
    )

    assert patch_response.status_code == 200
    assert len(patch_response.json()["description"]) == 5000


@pytest.mark.asyncio
async def test_patch_rejects_description_above_maximum_length(client):
    create_response = await client.post(
        "/api/v1/books/",
        json={
            "title": "Description Test Book",
            "author": "Test Author",
            "year": 2020,
            "genre": "Testing",
            "pages": 100,
        },
    )

    assert create_response.status_code == 201

    book_id = create_response.json()["book_id"]
    description = "A" * 5001

    patch_response = await client.patch(
        f"/api/v1/books/{book_id}",
        json={"description": description},
    )

    assert patch_response.status_code == 422
