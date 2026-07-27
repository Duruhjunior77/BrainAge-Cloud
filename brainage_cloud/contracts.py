from __future__ import annotations

from pathlib import Path
from typing import Protocol

from brainage_cloud.records import SubjectRecord


class StorageBackend(Protocol):
    def upload_t1w(self, subject: SubjectRecord) -> str:
        """Upload or register a T1w image and return its durable URI."""

    def subject_exists(self, subject_id: str) -> bool:
        """Return whether a durable subject record exists."""


class FreeSurferBackend(Protocol):
    version: str

    def submit(self, subject: SubjectRecord) -> str:
        """Submit FreeSurfer and return the output URI or job output location."""

    def outputs_complete(self, output_uri: str) -> bool:
        """Validate that mandatory FreeSurfer outputs exist."""


class QualityControlBackend(Protocol):
    def run(self, subject: SubjectRecord) -> str:
        """Return a normalized QC status such as passed, failed, or review."""


class FeatureBackend(Protocol):
    def extract(self, subject: SubjectRecord) -> str:
        """Extract model-ready features and return the output table URI."""


class ManifestBackend(Protocol):
    def get(self, subject_id: str) -> SubjectRecord | None:
        """Read a subject record."""

    def upsert(self, subject: SubjectRecord) -> None:
        """Create or update a subject record."""
