
import logging

from app.config import get_settings
from app.core.exceptions import DataQualityError
from app.core.monitoring import PipelineMetrics
from app.database.repository import save_records
from app.ingestion.extract import APIClient
from app.pipeline.quarantine import save_invalid_records
from app.transformation.clean import clean_records
from app.validation.expectations import run_data_quality_checks
from app.validation.validate import validate_records

logger = logging.getLogger(__name__)


def run_pipeline() -> PipelineMetrics:
    """Execute the complete data quality pipeline."""

    settings = get_settings()
    metrics = PipelineMetrics()

    logger.info(
        "Pipeline execution started",
        extra={"run_id": metrics.run_id},
    )

    try:
        # 1. Extract
        client = APIClient(
            api_url=settings.api_url,
            timeout=settings.api_timeout,
            max_retries=settings.api_max_retries,
        )
        raw_records = client.fetch()
        metrics.records_fetched = len(raw_records)

        # 2. Validate with Pydantic
        valid_records, invalid_records = validate_records(raw_records)

        metrics.records_valid = len(valid_records)
        metrics.records_invalid = len(invalid_records)

        # 3. Save invalid records to quarantine
       quarantine_path = save_invalid_records(
    invalid_records,
    run_id=metrics.run_id,
)

        if quarantine_path:
            logger.info(
                "Quarantine file created",
                extra={"path": str(quarantine_path)},
            )

        # 4. Enforce invalid-record threshold
        if metrics.records_invalid > settings.max_invalid_records:
            raise DataQualityError(
                "Invalid record count exceeds configured threshold: "
                f"{metrics.records_invalid} > "
                f"{settings.max_invalid_records}"
            )

        if not valid_records:
            raise DataQualityError(
                "No valid records available for processing"
            )

        # 5. Run Great Expectations checks
        quality_report = run_data_quality_checks(valid_records)

        if not quality_report["success"]:
            raise DataQualityError(
                "Great Expectations checks failed: "
                f"{quality_report['failed_checks']}"
            )

        # 6. Transform
        cleaned_records = clean_records(valid_records)
        metrics.records_cleaned = len(cleaned_records)

        # 7. Load into PostgreSQL
        metrics.records_loaded = save_records(
            cleaned_records,
            batch_size=settings.batch_size,
        )

        logger.info(
            "Pipeline execution completed successfully",
            extra={
                "run_id": metrics.run_id,
                "quality_report": quality_report,
            },
        )

        return metrics

    except Exception:
        metrics.errors += 1
        logger.exception(
            "Pipeline execution failed",
            extra={"run_id": metrics.run_id},
        )
        raise

    finally:
        metrics.finish()

        logger.info(
            "Pipeline execution metrics",
            extra=metrics.to_dict(),
        )
