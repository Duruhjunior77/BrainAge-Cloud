from __future__ import annotations

from brainage_cloud.exceptions import InvalidTransitionError
from brainage_cloud.records import PipelineStage, SubjectRecord, SubjectStatus


_NEXT_STAGE = {
    PipelineStage.INGEST: PipelineStage.VALIDATE,
    PipelineStage.VALIDATE: PipelineStage.UPLOAD,
    PipelineStage.UPLOAD: PipelineStage.FREESURFER,
    PipelineStage.FREESURFER: PipelineStage.QC,
    PipelineStage.QC: PipelineStage.FEATURES,
    PipelineStage.FEATURES: PipelineStage.MODEL,
    PipelineStage.MODEL: PipelineStage.COMPLETE,
}


def mark_running(subject: SubjectRecord) -> None:
    subject.status = SubjectStatus.RUNNING
    subject.last_error = None


def mark_failed(subject: SubjectRecord, error: Exception) -> None:
    subject.status = SubjectStatus.FAILED
    subject.last_error = f"{type(error).__name__}: {error}"


def advance(subject: SubjectRecord) -> None:
    if subject.current_stage == PipelineStage.COMPLETE:
        raise InvalidTransitionError(
            f"{subject.subject_id} is already complete and cannot advance."
        )

    subject.current_stage = _NEXT_STAGE[subject.current_stage]
    subject.status = (
        SubjectStatus.SUCCEEDED
        if subject.current_stage == PipelineStage.COMPLETE
        else SubjectStatus.PENDING
    )
