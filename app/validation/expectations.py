
import logging

import pandas as pd
from great_expectations.dataset import PandasDataset

from app.core.exceptions import DataQualityError
from app.validation.schemas import PostSchema

logger = logging.getLogger(__name__)


def run_data_quality_checks(
    records: list[PostSchema],
) -> dict:
    """Run Great Expectations checks on the validated dataset."""

    if not records:
        raise DataQualityError("Cannot validate an empty dataset")

    dataframe = pd.DataFrame(
        [record.model_dump() for record in records]
    )

    dataset = PandasDataset(dataframe)

    checks = {
        "id_not_null": dataset.expect_column_values_to_not_be_null(
            "id"
        ),
        "id_unique": dataset.expect_column_values_to_be_unique(
            "id"
        ),
        "id_positive": dataset.expect_column_values_to_be_between(
            "id",
            min_value=1,
        ),
        "user_id_not_null": dataset.expect_column_values_to_not_be_null(
            "user_id"
        ),
        "title_not_empty": dataset.expect_column_values_to_match_regex(
            "title",
            regex=r".*\S.*",
        ),
        "body_not_empty": dataset.expect_column_values_to_match_regex(
            "body",
            regex=r".*\S.*",
        ),
    }

    results = {
        name: {
            "success": result["success"],
            "element_count": result.get("result", {}).get(
                "element_count", 0
            ),
            "unexpected_count": result.get("result", {}).get(
                "unexpected_count", 0
            ),
        }
        for name, result in checks.items()
    }

    failed_checks = [
        name
        for name, result in results.items()
        if not result["success"]
    ]

    summary = {
        "success": len(failed_checks) == 0,
        "total_checks": len(checks),
        "passed_checks": len(checks) - len(failed_checks),
        "failed_checks": failed_checks,
        "results": results,
    }

    logger.info(
        "Data quality checks completed",
        extra={
            "success": summary["success"],
            "passed_checks": summary["passed_checks"],
            "failed_checks": failed_checks,
        },
    )

    return summary
