# Pipeline API Blueprint

## Public API

```python
from brainage_cloud import Pipeline, PipelineStage, SubjectRecord

subject = SubjectRecord(
    subject_id="sub-001",
    dataset="ds003592",
    age=27,
    sex="F",
    t1w_uri="gs://bucket/raw/sub-001_T1w.nii.gz",
)

result = pipeline.run(
    subject,
    stop_after=PipelineStage.FEATURES,
    resume=True,
)
```

## Subject lifecycle

```text
INGEST
→ VALIDATE
→ UPLOAD
→ FREESURFER
→ QC
→ FEATURES
→ MODEL
→ COMPLETE
```

## Failure and resume behavior

- The subject manifest is updated before and after every stage.
- Failed stages retain the stage name and error message.
- `Pipeline.retry(subject_id)` retries the failed stage.
- Completed stages are not repeated during a resumed run.
- A subject becomes model-eligible only after passed FreeSurfer QC and successful feature extraction.

## Backend contracts

The orchestration layer does not directly depend on Google Cloud.

It depends on five interfaces:

1. `ManifestBackend`
2. `StorageBackend`
3. `FreeSurferBackend`
4. `QualityControlBackend`
5. `FeatureBackend`

The initial implementation includes local mock backends. Production Google Cloud implementations will follow without changing the public `Pipeline` API.

## Why the model stage is not implemented yet

Version 0.1.1 establishes the subject-processing contract first. Training and prediction will become separate model backends after the single-subject FreeSurfer cloud job is working and validated.
