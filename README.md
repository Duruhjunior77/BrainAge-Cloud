# BrainAge-Cloud

A cloud-first neuroimaging platform for reproducible brain-age estimation using structural MRI.

## Core scientific requirement

Cortical thickness is a required feature family. FreeSurfer processing is therefore a mandatory production stage for model-ready subjects.

## Planned architecture

- **GitHub** — source code, tests, configuration, documentation
- **Google Colab** — exploration, quality control, feature engineering, model training
- **Google Cloud Storage** — MRI data and derivatives
- **Google Cloud Batch / Compute Engine** — FreeSurfer, ANTs, and FSL on Ubuntu Linux

## First milestone

`v0.1.0 — Single-subject cortical-thickness pipeline`

Input:
- one T1-weighted MRI

Outputs:
- left/right regional cortical thickness
- cortical surface area
- cortical gray-matter volume
- subcortical volumes
- intracranial volume
- processing manifest update
- quality-control status

## Status

Initial repository scaffold.
