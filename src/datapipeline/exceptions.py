"""
exceptions.py — Custom exceptions for the data pipeline.
Using specific exceptions makes error handling cleaner and more testable.
"""


class PipelineError(Exception):
    """Base exception for all pipeline errors."""
    pass


class FileIngestionError(PipelineError):
    """Raised when a file cannot be loaded or has missing columns."""
    pass


class ValidationError(PipelineError):
    """Raised when data fails schema validation."""
    pass


class DatabaseConnectionError(PipelineError):
    """Raised when the database connection fails."""
    pass


class QueryExecutionError(PipelineError):
    """Raised when a SQL query fails to execute."""
    pass
