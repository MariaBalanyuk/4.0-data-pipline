
from app.validation.schemas import PostSchema
from app.validation.validate import validate_records


def valid_record() -> dict:
    return {
        "userId": 1,
        "id": 10,
        "title": "Test title",
        "body": "Test body",
    }


def test_validate_records_accepts_valid_record():
    valid, invalid = validate_records([valid_record()])

    assert len(valid) == 1
    assert len(invalid) == 0
    assert isinstance(valid[0], PostSchema)
    assert valid[0].user_id == 1


def test_validate_records_rejects_invalid_record():
    record = valid_record()
    record["id"] = -1

    valid, invalid = validate_records([record])

    assert len(valid) == 0
    assert len(invalid) == 1
    assert invalid[0]["index"] == 0


def test_validate_records_separates_valid_and_invalid():
    good_record = valid_record()
    bad_record = valid_record()
    bad_record["title"] = "   "

    valid, invalid = validate_records([good_record, bad_record])

    assert len(valid) == 1
    assert len(invalid) == 1


def test_validate_records_handles_empty_input():
    valid, invalid = validate_records([])

    assert valid == []
    assert invalid == []
