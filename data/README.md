# Data layout

`derived/` contains compact per-trajectory metrics and task-cell manifests.
`human_validation/` contains the currently identified final human annotations.
`rq3/` contains taxonomy cases, evidence cards, and the taxonomy specification.

Full trajectories and judge outputs are deliberately not copied into this Git
staging directory yet. They must first be deduplicated, licensed, anonymized,
and packaged with a machine-readable manifest and checksums.
