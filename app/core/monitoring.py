
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from uuid import uuid4


@dataclass
class PipelineMetrics:
    """Collect execution and data quality metrics."""

    run_id: str = field(default_factory=lambda: str(uuid4()))

    started_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    finished_at: datetime | None = None

    records_fetched: int = 0
    records_valid: int = 0
    records_invalid: int = 0
    records_cleaned: int = 0
    records_loaded: int = 0

    errors: int = 0

    def finish(self) -> None:
        """Mark pipeline execution as finished."""
        self.finished_at = datetime.now(timezone.utc)

    @property
    def duration_seconds(self) -> float:
        """Calculate pipeline execution duration."""
        end = self.finished_at or datetime.now(timezone.utc)
        return round((end - self.started_at).total_seconds(), 3)

    @property
    def quality_score(self) -> float:
        """Calculate the percentage of valid records."""
        if self.records_fetched == 0:
            return 0.0

        return round(
            self.records_valid / self.records_fetched * 100,
            2,
        )

    def to_dict(self) -> dict:
        """Export metrics as a dictionary."""
        result = asdict(self)
        result["duration_seconds"] = self.duration_seconds
        result["quality_score"] = self.quality_score

        return result
