from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, Optional


class PipelineStage(str, Enum):
    INGEST = "ingest"
    VALIDATE = "validate"
    UPLOAD = "upload"
    FREESURFER = "freesurfer"
    QC = "qc"
    FEATURES = "features"
    MODEL = "model"
    COMPLETE = "complete"


class SubjectStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    BLOCKED = "blocked"


@dataclass(slots=True)
class SubjectRecord:
    subject_id: str
    dataset: str
    age: float
    sex: str
    t1w_uri: str

    current_stage: PipelineStage = PipelineStage.INGEST
    status: SubjectStatus = SubjectStatus.PENDING

    freesurfer_version: Optional[str] = None
    freesurfer_output_uri: Optional[str] = None
    qc_status: Optional[str] = None
    feature_table_uri: Optional[str] = None
    model_eligible: bool = False

    last_error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        record = asdict(self)
        record["current_stage"] = self.current_stage.value
        record["status"] = self.status.value
        return record

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> "SubjectRecord":
        data = dict(payload)
        data["current_stage"] = PipelineStage(data.get("current_stage", PipelineStage.INGEST))
        data["status"] = SubjectStatus(data.get("status", SubjectStatus.PENDING))
        return cls(**data)
