from pathlib import Path

from brainage_cloud import Pipeline, PipelineStage, SubjectRecord
from brainage_cloud.backends import (
    LocalStorageBackend,
    MockFeatureBackend,
    MockFreeSurferBackend,
    MockQualityControlBackend,
)
from brainage_cloud.data.json_manifest import JsonManifest


def test_pipeline_reaches_model_eligible_features(tmp_path: Path):
    t1w = tmp_path / "sub-001_T1w.nii.gz"
    t1w.touch()

    pipeline = Pipeline(
        manifest=JsonManifest(tmp_path / "manifest.json"),
        storage=LocalStorageBackend(tmp_path / "storage"),
        freesurfer=MockFreeSurferBackend(tmp_path / "freesurfer"),
        quality_control=MockQualityControlBackend(),
        features=MockFeatureBackend(tmp_path / "features"),
    )

    subject = SubjectRecord(
        subject_id="sub-001",
        dataset="example",
        age=30,
        sex="F",
        t1w_uri=str(t1w),
    )

    result = pipeline.run(subject, stop_after=PipelineStage.FEATURES)

    assert result.current_stage == PipelineStage.MODEL
    assert result.model_eligible is True
    assert result.qc_status == "passed"
    assert result.feature_table_uri is not None


def test_pipeline_resumes_from_manifest(tmp_path: Path):
    t1w = tmp_path / "sub-002_T1w.nii.gz"
    t1w.touch()

    manifest = JsonManifest(tmp_path / "manifest.json")
    pipeline = Pipeline(
        manifest=manifest,
        storage=LocalStorageBackend(tmp_path / "storage"),
        freesurfer=MockFreeSurferBackend(tmp_path / "freesurfer"),
        quality_control=MockQualityControlBackend(),
        features=MockFeatureBackend(tmp_path / "features"),
    )

    subject = SubjectRecord(
        subject_id="sub-002",
        dataset="example",
        age=25,
        sex="M",
        t1w_uri=str(t1w),
    )

    first = pipeline.run(subject, stop_after=PipelineStage.UPLOAD)
    second = pipeline.run(subject, stop_after=PipelineStage.FEATURES, resume=True)

    assert first.current_stage == PipelineStage.FREESURFER
    assert second.model_eligible is True
