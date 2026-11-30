
import pytest

from app.core.exceptions import DataQualityError
from app.validation.expectations import run_data_quality_checks
from app.validation.schemas import PostSchema


def make_record(
    record_id: int = 1,
    user_id: int = 10,
) -> PostSchema:
    return PostSchema(
        id=record_id,
        userId=user_id,
        title="Valid title",
        body="Valid body",
    )


@pytest.mark.quality
def test_quality_checks_pass_for_valid_dataset():
    records = [
        make_record(1, 10),
        make_record(2, 20),
        make_record(3, 30),
    ]

    result = run_data_quality_checks(records)

    assert result["success"] is True
    assert result["failed_checks"] == []
    assert result["passed_checks"] == result["total_checks"]


@pytest.mark.quality
def test_quality_checks_fail_for_duplicate_ids():
    records = [
        make_record(1, 10),
        make_record(1, 20),
    ]

    result = run_data_quality_checks(records)

    assert result["success"] is False
    assert "id_unique" in result["failed_checks"]


@pytest.mark.quality
def test_quality_checks_reject_empty_dataset():
    with pytest.raises(DataQualityError):
        run_data_quality_checks([])
