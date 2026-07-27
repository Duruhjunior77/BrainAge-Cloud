# Subject Lifecycle

| Stage | Input requirement | Success output |
|---|---|---|
| Ingest | Subject metadata | Registered manifest record |
| Validate | T1w filename and metadata | Valid subject |
| Upload | Accessible T1w file | Durable cloud URI |
| FreeSurfer | Valid T1w URI | Complete FreeSurfer subject directory |
| QC | Required FreeSurfer files | `passed`, `review`, or `failed` |
| Features | Passed QC | Model-ready cortical and subcortical feature table |
| Model | Model-eligible subject | Prediction or training inclusion |
| Complete | Successful model stage | Final subject record |

Cortical thickness is mandatory. A subject cannot become model-eligible without both `lh.thickness` and `rh.thickness`, the required regional statistics, passed QC, and a completed feature table.
