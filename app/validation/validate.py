
import logging
from typing import Any

from pydantic import ValidationError

from app.validation.schemas import PostSchema

logger = logging.getLogger(__name__)


def validate_records(
    raw_records: list[dict[str, Any]],
) -> tuple[list[PostSchema], list[dict[str, Any]]]:
    """Validate incoming records and separate invalid records."""

    valid_records: list[PostSchema] = []
    invalid_records: list[dict[str, Any]] = []

    for index, record in enumerate(raw_records):
        try:
            validated = PostSchema.model_validate(record)
            valid_records.append(validated)

        except ValidationError as exc:
            invalid_records.append(
                {
                    "index": index,
                    "record": record,
                    "errors": exc.errors(include_input=False),
                }
            )

            logger.warning(
                "Record validation failed",
                extra={
                    "record_index": index,
                    "validation_errors": exc.errors(
                        include_input=False
                    ),
                },
            )

    logger.info(
        "Schema validation completed",
        extra={
            "total_records": len(raw_records),
            "valid_records": len(valid_records),
            "invalid_records": len(invalid_records),
        },
    )

    return valid_records, invalid_records
