from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, model_validator


def validate_isbn_format(value: str | None) -> str | None:
    """Проверить формат ISBN-10 или ISBN-13."""

    if value is None:
        return value

    clean = value.replace("-", "").replace(" ", "")

    if len(clean) == 10:
        # В ISBN-10 последним символом может быть X.
        if not clean[:9].isdigit() or clean[-1] not in "0123456789X":
            raise ValueError("Invalid ISBN-10 format")

    elif len(clean) == 13:
        if not clean.isdigit():
            raise ValueError("ISBN-13 must contain only digits")

    else:
        raise ValueError("ISBN must be 10 or 13 characters long")

    return clean


class BookBase(BaseModel):
    """Базовая схема с общими полями."""

    title: str = Field(..., min_length=1, max_length=500)
    author: str = Field(..., min_length=1, max_length=300)
    year: int = Field(..., ge=1000, le=2100)
    genre: str = Field(..., min_length=1, max_length=100)
    pages: int = Field(..., gt=0, le=2147483647)


class BookCreate(BookBase):
    """Схема для создания книги."""

    isbn: str | None = Field(None, min_length=10, max_length=20)
    description: str | None = Field(None, max_length=5000)

    @field_validator("isbn")
    @classmethod
    def validate_isbn(cls, value: str | None) -> str | None:
        """Проверить формат ISBN."""

        return validate_isbn_format(value)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "Clean Code",
                    "author": "Robert Martin",
                    "year": 2008,
                    "genre": "Programming",
                    "pages": 464,
                    "isbn": "978-0132350884",
                    "description": "A Handbook of Agile Software Craftsmanship",
                }
            ]
        }
    }


class BookUpdate(BaseModel):
    """Схема для обновления книги (все поля опциональны)."""

    title: str | None = Field(None, min_length=1, max_length=500)
    author: str | None = Field(None, min_length=1, max_length=300)
    year: int | None = Field(None, ge=1000, le=2100)
    genre: str | None = Field(None, min_length=1, max_length=100)
    pages: int | None = Field(None, gt=0, le=2147483647)
    available: bool | None = None
    isbn: str | None = Field(None, min_length=10, max_length=20)
    description: str | None = Field(None, max_length=5000)

    @field_validator("isbn")
    @classmethod
    def validate_isbn(cls, value: str | None) -> str | None:
        """Проверить формат ISBN."""

        return validate_isbn_format(value)

    @model_validator(mode="after")
    def validate_required_fields_not_null(self) -> "BookUpdate":
        """Запретить null для обязательных полей книги."""

        required_fields = (
            "title",
            "author",
            "year",
            "genre",
            "pages",
            "available",
        )

        for field in required_fields:
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")

        return self


class ShowBook(BookBase):
    """Схема для отображения книги (response)."""

    book_id: UUID
    available: bool
    isbn: str | None = None
    description: str | None = None
    extra: dict | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "book_id": "123e4567-e89b-12d3-a456-426614174000",
                    "title": "Clean Code",
                    "author": "Robert Martin",
                    "year": 2008,
                    "genre": "Programming",
                    "pages": 464,
                    "available": True,
                    "isbn": "978-0132350884",
                    "description": "A Handbook of Agile Software Craftsmanship",
                    "extra": {
                        "cover_url": "https://covers.openlibrary.org/b/id/123-L.jpg",
                        "subjects": [
                            "Computer Science",
                            "Software Engineering",
                        ],
                    },
                    "created_at": "2024-01-01T12:00:00",
                    "updated_at": "2024-01-01T12:00:00",
                }
            ]
        },
    }


class BookFilters(BaseModel):
    """Фильтры для поиска книг."""

    title: str | None = Field(
        None,
        description="Поиск по названию (частичное совпадение)",
    )
    author: str | None = Field(
        None,
        description="Поиск по автору (частичное совпадение)",
    )
    genre: str | None = Field(
        None,
        description="Точное совпадение жанра",
    )
    year: int | None = Field(
        None,
        description="Точное совпадение года",
    )
    available: bool | None = Field(
        None,
        description="Фильтр по доступности",
    )
