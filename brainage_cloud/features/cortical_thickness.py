from __future__ import annotations

from pathlib import Path
from typing import Dict


def required_freesurfer_outputs(subject_dir: str | Path) -> Dict[str, bool]:
    subject_path = Path(subject_dir)
    relative_paths = [
        "stats/lh.aparc.stats",
        "stats/rh.aparc.stats",
        "stats/aseg.stats",
        "surf/lh.thickness",
        "surf/rh.thickness",
    ]
    return {
        relative_path: (subject_path / relative_path).exists()
        for relative_path in relative_paths
    }


def is_model_eligible(subject_dir: str | Path, qc_passed: bool) -> bool:
    outputs = required_freesurfer_outputs(subject_dir)
    return qc_passed and all(outputs.values())
