
import json

from app.pipeline import quarantine


def test_save_invalid_records_creates_jsonl_file(tmp_path, monkeypatch):
    monkeypatch.setattr(quarantine, "QUARANTINE_DIR", tmp_path)

    invalid_records = [
        {
            "index": 0,
            "record": {"id": -1},
            "errors": [{"type": "greater_than"}],
        }
    ]

    result = quarantine.save_invalid_records(
        invalid_records,
        run_id="test-run-001",
    )

    file_path = tmp_path / "invalid_test-run-001.jsonl"

    assert result == 1
    assert file_path.exists()

    with file_path.open("r", encoding="utf-8") as file:
        saved_records = [json.loads(line) for line in file]

    assert len(saved_records) == 1
    assert saved_records[0]["record"]["id"] == -1


def test_save_invalid_records_returns_zero_for_empty_list(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(quarantine, "QUARANTINE_DIR", tmp_path)

    result = quarantine.save_invalid_records(
        [],
        run_id="test-run-002",
    )

    assert result == 0
    assert list(tmp_path.iterdir()) == []


def test_save_invalid_records_creates_directory(tmp_path, monkeypatch):
    quarantine_dir = tmp_path / "new_quarantine"

    monkeypatch.setattr(
        quarantine,
        "QUARANTINE_DIR",
        quarantine_dir,
    )

    result = quarantine.save_invalid_records(
        [{"index": 0, "record": {}, "errors": []}],
        run_id="test-run-003",
    )

    assert result == 1
    assert quarantine_dir.exists()
    assert (quarantine_dir / "invalid_test-run-003.jsonl").exists()
