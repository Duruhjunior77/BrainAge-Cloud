from __future__ import annotations

from dataclasses import replace

from brainage_cloud.contracts import (
    FeatureBackend,
    FreeSurferBackend,
    ManifestBackend,
    QualityControlBackend,
    StorageBackend,
)
from brainage_cloud.exceptions import InvalidSubjectError, StageExecutionError
from brainage_cloud.state_machine import advance, mark_failed, mark_running
from brainage_cloud.records import PipelineStage, SubjectRecord, SubjectStatus


class Pipeline:
    """Coordinates a subject through the BrainAge-Cloud lifecycle.

    Cloud providers and neuroimaging tools are injected as backends. This keeps
    the public API stable while allowing local mocks, Google Cloud Batch,
    Compute Engine, or another provider to be used later.
    """

    def __init__(
        self,
        *,
        manifest: ManifestBackend,
        storage: StorageBackend,
        freesurfer: FreeSurferBackend,
        quality_control: QualityControlBackend,
        features: FeatureBackend,
    ) -> None:
        self.manifest = manifest
        self.storage = storage
        self.freesurfer = freesurfer
        self.quality_control = quality_control
        self.features = features

    def register(self, subject: SubjectRecord, *, overwrite: bool = False) -> SubjectRecord:
        existing = self.manifest.get(subject.subject_id)
        if existing and not overwrite:
            return existing

        self._validate_metadata(subject)
        self.manifest.upsert(subject)
        return subject

    def run(
        self,
        subject: SubjectRecord,
        *,
        stop_after: PipelineStage = PipelineStage.FEATURES,
        resume: bool = True,
    ) -> SubjectRecord:
        current = self.manifest.get(subject.subject_id) if resume else None
        current = current or self.register(subject)

        while current.current_stage != PipelineStage.COMPLETE:
            if self._stage_rank(current.current_stage) > self._stage_rank(stop_after):
                break

            try:
                mark_running(current)
                self.manifest.upsert(current)
                self._execute_current_stage(current)
                advance(current)
                self.manifest.upsert(current)
            except Exception as exc:
                mark_failed(current, exc)
                self.manifest.upsert(current)
                raise StageExecutionError(
                    f"Stage '{current.current_stage}' failed for {current.subject_id}"
                ) from exc

            if current.current_stage == PipelineStage.COMPLETE:
                break
            if self._stage_rank(current.current_stage) > self._stage_rank(stop_after):
                break

        return current

    def status(self, subject_id: str) -> SubjectRecord | None:
        return self.manifest.get(subject_id)

    def retry(self, subject_id: str) -> SubjectRecord:
        subject = self.manifest.get(subject_id)
        if subject is None:
            raise KeyError(subject_id)
        if subject.status != SubjectStatus.FAILED:
            return subject
        subject.status = SubjectStatus.PENDING
        subject.last_error = None
        self.manifest.upsert(subject)
        return self.run(subject, resume=True)

    def _execute_current_stage(self, subject: SubjectRecord) -> None:
        stage = subject.current_stage

        if stage == PipelineStage.INGEST:
            self._validate_metadata(subject)

        elif stage == PipelineStage.VALIDATE:
            self._validate_t1w(subject)

        elif stage == PipelineStage.UPLOAD:
            subject.t1w_uri = self.storage.upload_t1w(subject)

        elif stage == PipelineStage.FREESURFER:
            subject.freesurfer_version = self.freesurfer.version
            subject.freesurfer_output_uri = self.freesurfer.submit(subject)
            if not self.freesurfer.outputs_complete(subject.freesurfer_output_uri):
                raise RuntimeError("Mandatory FreeSurfer outputs are incomplete.")

        elif stage == PipelineStage.QC:
            subject.qc_status = self.quality_control.run(subject)
            if subject.qc_status not in {"passed", "review"}:
                subject.model_eligible = False
                raise RuntimeError(f"FreeSurfer QC did not pass: {subject.qc_status}")

        elif stage == PipelineStage.FEATURES:
            if subject.qc_status != "passed":
                raise RuntimeError("Feature extraction requires passed QC.")
            subject.feature_table_uri = self.features.extract(subject)
            subject.model_eligible = True

        elif stage == PipelineStage.MODEL:
            # Model training/prediction becomes a separate backend in v0.2.
            if not subject.model_eligible:
                raise RuntimeError("Subject is not eligible for model use.")

    @staticmethod
    def _validate_metadata(subject: SubjectRecord) -> None:
        if not subject.subject_id.strip():
            raise InvalidSubjectError("subject_id is required.")
        if not subject.dataset.strip():
            raise InvalidSubjectError("dataset is required.")
        if subject.age <= 0:
            raise InvalidSubjectError("age must be greater than zero.")
        if not subject.sex.strip():
            raise InvalidSubjectError("sex is required.")
        if not subject.t1w_uri.strip():
            raise InvalidSubjectError("t1w_uri is required.")

    @staticmethod
    def _validate_t1w(subject: SubjectRecord) -> None:
        valid_suffix = subject.t1w_uri.endswith((".nii", ".nii.gz"))
        if not valid_suffix:
            raise InvalidSubjectError(
                "The T1w input must use a .nii or .nii.gz filename."
            )

    @staticmethod
    def _stage_rank(stage: PipelineStage) -> int:
        return list(PipelineStage).index(stage)
