
from app.transformation.clean import clean_records
from app.validation.schemas import PostSchema


def test_clean_records_normalizes_whitespace():
    record = PostSchema(
        id=1,
        userId=10,
        title="  Hello     world  ",
        body="  Some    text\nwith spaces  ",
    )

    result = clean_records([record])

    assert len(result) == 1
    assert result[0].title == "Hello world"
    assert result[0].body == "Some text with spaces"


def test_clean_records_calculates_title_length():
    record = PostSchema(
        id=2,
        userId=10,
        title="Data Quality",
        body="Pipeline test",
    )

    result = clean_records([record])

    assert result[0].title_length == len("Data Quality")


def test_clean_records_handles_empty_list():
    result = clean_records([])

    assert result == []


def test_clean_records_preserves_record_ids():
    records = [
        PostSchema(
            id=1,
            userId=10,
            title="First",
            body="First body",
        ),
        PostSchema(
            id=2,
            userId=20,
            title="Second",
            body="Second body",
        ),
    ]

    result = clean_records(records)

    assert [item.id for item in result] == [1, 2]
