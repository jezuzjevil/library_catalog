"""normalize existing ISBN values

Revision ID: e5565e5eb915
Revises: 1379b3923824
Create Date: 2026-12-04 17:33:34.535116

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e5565e5eb915"
down_revision: str | Sequence[str] | None = "1379b3923824"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Normalize existing ISBN values."""

    connection = op.get_bind()

    duplicates = connection.execute(sa.text("""
            SELECT
                REPLACE(REPLACE(isbn, '-', ''), ' ', '') AS normalized_isbn,
                array_agg(isbn) AS original_isbns
            FROM books
            WHERE isbn IS NOT NULL
            GROUP BY normalized_isbn
            HAVING COUNT(*) > 1
            """)).all()

    if duplicates:
        raise RuntimeError(
            f"Duplicate ISBN values found after normalization: {duplicates}"
        )

    connection.execute(sa.text("""
            UPDATE books
            SET isbn = REPLACE(REPLACE(isbn, '-', ''), ' ', '')
            WHERE isbn IS NOT NULL
              AND (isbn LIKE '%-%' OR isbn LIKE '% %')
            """))


def downgrade() -> None:
    """No data downgrade is possible after ISBN normalization."""
