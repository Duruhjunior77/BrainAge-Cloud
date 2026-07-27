class BrainAgeCloudError(Exception):
    """Base exception for BrainAge-Cloud."""


class InvalidSubjectError(BrainAgeCloudError):
    """Raised when required subject metadata or imaging input is invalid."""


class InvalidTransitionError(BrainAgeCloudError):
    """Raised when a subject is moved through the pipeline incorrectly."""


class StageExecutionError(BrainAgeCloudError):
    """Raised when a processing stage fails."""
