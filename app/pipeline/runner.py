
import logging

from app.config import get_settings
from app.core.exceptions import DataQualityError
from app.core.monitoring import PipelineMetrics
from app.database.connection import check_database_connection
from app.database.repository import save_records
from app.ingestion.extract import APIClient
from app.pipeline.quarantine import save_invalid_records
from app.transformation.clean import clean_records
from app.validation.expectations import run_data_quality_checks
from app.validation.validate import validate_records

logger = logging.getLogger(__name__)


def run_pipeline() -> dict:
    """Execute the complete data quality pipeline."""

    settings = get_settings()
    metrics = PipelineMetrics()

    logger.info(
        "Pipeline execution started",
        extra={"run_id": metrics.run_id},
    )

    try:
        # 1. Check database availability.
        check_database_connection()

        # 2. Extract records from API.
        client = APIClient(
            api_url=settings.api_url,
            timeout=settings.api_timeout,
            max_retries=settings.api_max_retries,
        )

        raw_records = client.fetch()
        metrics.records_fetched = len(raw_records)

        if not raw_records:
            raise DataQualityError(
                "API returned an empty dataset"
            )

        # 3. Validate records with Pydantic.
        valid_records, invalid_records = validate_records(
            raw_records
        )

        metrics.records_valid = len(valid_records)
        metrics.records_invalid = len(invalid_records)

        # 4. Save invalid records to quarantine.
        save_invalid_records(
            invalid_records,
            metrics.run_id,
        )

        # 5. Enforce the invalid-record threshold.
        if len(invalid_records) > settings.max_invalid_records:
            raise DataQualityError(
                "Invalid record threshold exceeded: "
                f"{len(invalid_records)} invalid records, "
                f"maximum allowed is "
                f"{settings.max_invalid_records}"
            )

        if not valid_records:
            raise DataQualityError(
                "No valid records available for processing"
            )

        # 6. Run Great Expectations checks.
        quality_report = run_data_quality_checks(
            valid_records
        )

        if not quality_report["success"]:
            raise DataQualityError(
                "Dataset failed Great Expectations checks: "
                f"{quality_report['failed_checks']}"
            )

        # 7. Clean and normalize records.
        cleaned_records = clean_records(valid_records)
        metrics.records_cleaned = len(cleaned_records)

        # 8. Load records into PostgreSQL.
        metrics.records_loaded = save_records(
            cleaned_records,
            batch_size=settings.batch_size,
        )

        metrics.finish()

        result = {
            "status": "success",
            "metrics": metrics.to_dict(),
            "quality_report": quality_report,
        }

        logger.info(
            "Pipeline execution completed successfully",
            extra=result,
        )

        return result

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
            "Pipeline execution summary",
            extra=metrics.to_dict(),
        )
