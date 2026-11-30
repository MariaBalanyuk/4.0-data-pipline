
class PipelineError(Exception):
    """Base exception for all pipeline-related errors."""


class ExtractionError(PipelineError):
    """Raised when data extraction from an external source fails."""


class ValidationError(PipelineError):
    """Raised when data validation cannot be completed."""


class DataQualityError(PipelineError):
    """Raised when dataset quality requirements are not satisfied."""


class TransformationError(PipelineError):
    """Raised when data transformation fails."""


class DatabaseError(PipelineError):
    """Raised when a database operation fails."""


class ConfigurationError(PipelineError):
    """Raised when application configuration is invalid."""
