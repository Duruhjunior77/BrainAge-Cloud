# BrainAge-Cloud v0.1.1 Update

Copy this update into the root of the existing `BrainAge-Cloud` repository.

Then run:

```powershell
git add .
git commit -m "Add resumable pipeline API and subject lifecycle"
git push
```

Test locally:

```powershell
python -m pip install -e ".[dev]"
pytest
python examples/run_local_mock_pipeline.py
```

The mock pipeline does **not** run real FreeSurfer. It verifies the orchestration, state tracking, failure handling, resume behavior, and cortical-thickness eligibility contract before cloud infrastructure is connected.
