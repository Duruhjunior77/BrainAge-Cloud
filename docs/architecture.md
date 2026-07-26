# Architecture

```text
GitHub
  ↓
Google Colab
  ↔ Google Cloud Storage
        ↓
Google Cloud Batch / Compute Engine
        ↓
Ubuntu + FreeSurfer + ANTs + FSL
        ↓
Google Cloud Storage
        ↓
Colab feature extraction and model training
```

## Model eligibility rule

A participant becomes eligible for brain-age model training only when:

1. the T1-weighted MRI and required metadata are valid;
2. FreeSurfer completes successfully;
3. left and right cortical-thickness outputs exist;
4. required regional statistics exist;
5. FreeSurfer quality control passes;
6. feature extraction completes successfully.
