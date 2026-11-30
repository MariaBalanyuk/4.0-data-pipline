
import pytest
from sqlalchemy import text

from app.database.connection import check_database_connection, get_engine
from app.database.repository import save_records
from app.validation.schemas import CleanPostSchema


@pytest.mark.integration
def test_database_insert_and_update():
    try:
        check_database_connection()
    except Exception:
        pytest.skip("PostgreSQL is not available")

    engine = get_engine()
    test_id = 987654321

    first_record = CleanPostSchema(
        id=test_id,
        user_id=100,
        title="Original title",
        body="Original body",
        title_length=len("Original title"),
    )

    updated_record = CleanPostSchema(
        id=test_id,
        user_id=200,
        title="Updated title",
        body="Updated body",
        title_length=len("Updated title"),
    )

    try:
        with engine.begin() as connection:
            connection.execute(
                text("DELETE FROM posts WHERE id = :id"),
                {"id": test_id},
            )

        inserted = save_records([first_record])
        assert inserted == 1

        updated = save_records([updated_record])
        assert updated == 1

        with engine.connect() as connection:
            result = connection.execute(
                text(
                    """
                    SELECT user_id, title, body, title_length
                    FROM posts
                    WHERE id = :id
                    """
                ),
                {"id": test_id},
            ).mappings().one()

        assert result["user_id"] == 200
        assert result["title"] == "Updated title"
        assert result["body"] == "Updated body"
        assert result["title_length"] == len("Updated title")

    finally:
        with engine.begin() as connection:
            connection.execute(
                text("DELETE FROM posts WHERE id = :id"),
                {"id": test_id},
            )
