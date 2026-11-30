import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

QUARANTINE_DIR = Path("data/quarantine")


def save_invalid_records(
    records: list[dict[str, Any]],
    run_id: str,
) -> int:
    """Save invalid records as JSON Lines for later inspection."""

    if not records:
        return 0

    QUARANTINE_DIR.mkdir(parents=True, exist_ok=True)

    file_path = QUARANTINE_DIR / f"invalid_{run_id}.jsonl"

    try:
        with file_path.open("a", encoding="utf-8") as file:
            for record in records:
                file.write(
                    json.dumps(
                        record,
                        ensure_ascii=False,
                        default=str,
                    )
                    + "\n"
                )

    except OSError:
        logger.exception(
            "Could not write invalid records to quarantine",
            extra={"file_path": str(file_path)},
        )
        raise

    logger.warning(
        "Invalid records saved to quarantine",
        extra={
            "records_saved": len(records),
            "file_path": str(file_path),
        },
    )

    return len(records)
