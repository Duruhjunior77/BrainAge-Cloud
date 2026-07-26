import pandas as pd
import pytest

from brainage_cloud.data.manifests import load_manifest


def test_manifest_rejects_missing_columns(tmp_path):
    path = tmp_path / "manifest.csv"
    pd.DataFrame({"subject_id": ["sub-001"]}).to_csv(path, index=False)

    with pytest.raises(ValueError):
        load_manifest(path)
