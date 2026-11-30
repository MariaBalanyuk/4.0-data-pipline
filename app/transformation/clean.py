
import logging

from app.core.exceptions import TransformationError
from app.validation.schemas import CleanPostSchema, PostSchema

logger = logging.getLogger(__name__)


def _normalize_text(value: str) -> str:
    """Remove redundant whitespace from text."""
    return " ".join(value.split())


def clean_records(
    records: list[PostSchema],
) -> list[CleanPostSchema]:
    """Normalize validated records and prepare them for storage."""

    cleaned_records: list[CleanPostSchema] = []

    try:
        for record in records:
            title = _normalize_text(record.title)
            body = _normalize_text(record.body)

            cleaned = CleanPostSchema(
                id=record.id,
                user_id=record.user_id,
                title=title,
                body=body,
                title_length=len(title),
            )

            cleaned_records.append(cleaned)

    except Exception as exc:
        logger.exception("Data transformation failed")
        raise TransformationError(
            "Could not transform validated records"
        ) from exc

    logger.info(
        "Data transformation completed",
        extra={
            "input_records": len(records),
            "cleaned_records": len(cleaned_records),
        },
    )

    return cleaned_records
