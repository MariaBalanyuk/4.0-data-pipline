
import logging

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError

from app.core.exceptions import DatabaseError
from app.database.connection import get_engine
from app.database.models import PostRecord
from app.validation.schemas import CleanPostSchema

logger = logging.getLogger(__name__)


def save_records(
    records: list[CleanPostSchema],
    batch_size: int = 500,
) -> int:
    """Insert or update cleaned records in PostgreSQL."""

    if not records:
        logger.info("No records to save")
        return 0

    if batch_size <= 0:
        raise ValueError("batch_size must be greater than zero")

    engine = get_engine()
    total_saved = 0

    try:
        with engine.begin() as connection:
            for start in range(0, len(records), batch_size):
                batch = records[start : start + batch_size]

                values = [
                    record.model_dump()
                    for record in batch
                ]

                statement = insert(PostRecord).values(values)

                update_fields = {
                    "user_id": statement.excluded.user_id,
                    "title": statement.excluded.title,
                    "body": statement.excluded.body,
                    "title_length": statement.excluded.title_length,
                }

                statement = statement.on_conflict_do_update(
                    index_elements=[PostRecord.id],
                    set_=update_fields,
                )

                connection.execute(statement)
                total_saved += len(batch)

    except SQLAlchemyError as exc:
        logger.exception("Failed to save records to PostgreSQL")
        raise DatabaseError(
            "Could not save records to database"
        ) from exc

    logger.info(
        "Database loading completed",
        extra={
            "records_saved": total_saved,
            "batch_size": batch_size,
        },
    )

    return total_saved
