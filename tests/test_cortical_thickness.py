from brainage_cloud.features.cortical_thickness import is_model_eligible


def test_subject_is_not_eligible_without_outputs(tmp_path):
    assert is_model_eligible(tmp_path, qc_passed=True) is False
