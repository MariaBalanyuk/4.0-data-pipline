
from app.core.monitoring import PipelineMetrics


def test_metrics_initial_values():
    metrics = PipelineMetrics()

    assert metrics.records_fetched == 0
    assert metrics.records_valid == 0
    assert metrics.records_invalid == 0
    assert metrics.records_loaded == 0
    assert metrics.errors == 0


def test_quality_score():
    metrics = PipelineMetrics()
    metrics.records_fetched = 100
    metrics.records_valid = 95

    assert metrics.quality_score == 95.0


def test_quality_score_with_no_records():
    metrics = PipelineMetrics()

    assert metrics.quality_score == 0.0


def test_metrics_finish():
    metrics = PipelineMetrics()
    metrics.finish()

    assert metrics.finished_at is not None
    assert metrics.duration_seconds >= 0


def test_metrics_to_dict():
    metrics = PipelineMetrics()
    metrics.records_fetched = 10
    metrics.records_valid = 8

    result = metrics.to_dict()

    assert result["records_fetched"] == 10
    assert result["records_valid"] == 8
    assert result["quality_score"] == 80.0
    assert "run_id" in result
    assert "duration_seconds" in result
