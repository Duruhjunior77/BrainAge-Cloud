from pathlib import Path

from brainage_cloud import Pipeline, PipelineStage, SubjectRecord
from brainage_cloud.backends import (
    LocalStorageBackend,
    MockFeatureBackend,
    MockFreeSurferBackend,
    MockQualityControlBackend,
)
from brainage_cloud.data.json_manifest import JsonManifest


workspace = Path("demo_workspace")
workspace.mkdir(exist_ok=True)

sample_t1w = workspace / "sub-001_T1w.nii.gz"
sample_t1w.touch(exist_ok=True)

pipeline = Pipeline(
    manifest=JsonManifest(workspace / "manifest.json"),
    storage=LocalStorageBackend(workspace / "storage"),
    freesurfer=MockFreeSurferBackend(workspace / "freesurfer"),
    quality_control=MockQualityControlBackend(),
    features=MockFeatureBackend(workspace / "features"),
)

subject = SubjectRecord(
    subject_id="sub-001",
    dataset="example",
    age=30,
    sex="F",
    t1w_uri=str(sample_t1w),
)

result = pipeline.run(subject, stop_after=PipelineStage.FEATURES)
print(result.to_dict())
