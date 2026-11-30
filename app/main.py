
import logging
import sys

from app.config import get_settings
from app.core.logger import setup_logging
from app.pipeline.run import run_pipeline


def main() -> int:
    """Application entry point."""

    settings = get_settings()
    setup_logging(settings.log_level)

    logger = logging.getLogger(__name__)

    try:
        metrics = run_pipeline()

        logger.info(
            "Application finished",
            extra={
                "run_id": metrics.run_id,
                "records_loaded": metrics.records_loaded,
                "quality_score": metrics.quality_score,
                "duration_seconds": metrics.duration_seconds,
            },
        )

        return 0

    except Exception:
        logger.exception("Application terminated with an error")
        return 1


if __name__ == "__main__":
    sys.exit(main())
