from sqlalchemy import asc, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from library_catalog.data.models.book import Book
from library_catalog.data.repositories.base_repository import BaseRepository


class BookRepository(BaseRepository[Book]):
    """Репозиторий для работы с книгами."""

    def __init__(self, session: AsyncSession):
        super().__init__(session, Book)

    async def find_by_filters(
        self,
        title: str | None = None,
        author: str | None = None,
        genre: str | None = None,
        year: int | None = None,
        available: bool | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Book]:
        """Поиск книг с фильтрацией."""

        stmt = select(Book)

        if title is not None:
            stmt = stmt.where(Book.title.ilike(f"%{title}%"))

        if author is not None:
            stmt = stmt.where(Book.author.ilike(f"%{author}%"))

        if genre is not None:
            stmt = stmt.where(Book.genre == genre)

        if year is not None:
            stmt = stmt.where(Book.year == year)

        if available is not None:
            stmt = stmt.where(Book.available == available)

        stmt = (
            stmt.order_by(
                desc(Book.created_at),
                asc(Book.book_id),
            )
            .limit(limit)
            .offset(offset)
        )

        result = await self.session.execute(stmt)

        return list(result.scalars().all())

    async def find_by_isbn(self, isbn: str) -> Book | None:
        """Найти книгу по ISBN."""

        stmt = select(Book).where(Book.isbn == isbn)

        result = await self.session.execute(stmt)

        return result.scalar_one_or_none()

    async def count_by_filters(
        self,
        title: str | None = None,
        author: str | None = None,
        genre: str | None = None,
        year: int | None = None,
        available: bool | None = None,
    ) -> int:
        """Подсчитать количество книг по фильтрам."""

        stmt = select(func.count(Book.book_id))

        if title is not None:
            stmt = stmt.where(Book.title.ilike(f"%{title}%"))

        if author is not None:
            stmt = stmt.where(Book.author.ilike(f"%{author}%"))

        if genre is not None:
            stmt = stmt.where(Book.genre == genre)

        if year is not None:
            stmt = stmt.where(Book.year == year)

        if available is not None:
            stmt = stmt.where(Book.available == available)

        result = await self.session.execute(stmt)

        return result.scalar_one()
