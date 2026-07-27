from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import unquote, urlparse

from brainage_cloud.records import SubjectRecord


def uri_to_path(uri: str) -> Path:
    parsed = urlparse(uri)

    if parsed.scheme == "file":
        path = unquote(parsed.path)

        if os.name == "nt" and path.startswith("/") and len(path) > 3 and path[2] == ":":
            path = path[1:]

        return Path(path)

    return Path(uri)


class LocalStorageBackend:
    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def upload_t1w(self, subject: SubjectRecord) -> str:
        source = Path(subject.t1w_uri)
        if not source.exists():
            raise FileNotFoundError(source)
        return source.resolve().as_uri()

    def subject_exists(self, subject_id: str) -> bool:
        return (self.root / subject_id).exists()


class MockFreeSurferBackend:
    version = "mock-0"

    def __init__(self, output_root: str | Path) -> None:
        self.output_root = Path(output_root)
        self.output_root.mkdir(parents=True, exist_ok=True)

    def submit(self, subject: SubjectRecord) -> str:
        subject_dir = self.output_root / subject.subject_id

        for relative in (
            "stats/lh.aparc.stats",
            "stats/rh.aparc.stats",
            "stats/aseg.stats",
            "surf/lh.thickness",
            "surf/rh.thickness",
        ):
            output = subject_dir / relative
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text("mock", encoding="utf-8")

        return subject_dir.resolve().as_uri()

    def outputs_complete(self, output_uri: str) -> bool:
        path = uri_to_path(output_uri)

        required = (
            "stats/lh.aparc.stats",
            "stats/rh.aparc.stats",
            "stats/aseg.stats",
            "surf/lh.thickness",
            "surf/rh.thickness",
        )

        return all((path / rel).exists() for rel in required)


class MockQualityControlBackend:
    def run(self, subject: SubjectRecord) -> str:
        return "passed"


class MockFeatureBackend:
    def __init__(self, output_root: str | Path) -> None:
        self.output_root = Path(output_root)
        self.output_root.mkdir(parents=True, exist_ok=True)

    def extract(self, subject: SubjectRecord) -> str:
        output = self.output_root / f"{subject.subject_id}_features.csv"
        output.write_text(
            "subject_id,lh_mean_thickness,rh_mean_thickness\n"
            f"{subject.subject_id},2.50,2.48\n",
            encoding="utf-8",
        )
        return output.resolve().as_uri()