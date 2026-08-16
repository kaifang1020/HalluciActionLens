# HalluciActionLens Artifact

This repository contains the anonymized research artifact for evaluating
halluci-action: mismatches between a tool-using agent's visible account and its
independently recorded execution trace.

The artifact supports two reproducibility paths:

1. **Paper-result reproduction** uses released per-trajectory judgments and
   derived tables. It does not require model API access.
2. **Full-pipeline reproduction** reruns claim extraction, forward validation,
   reverse validation, requirement labeling, and metric aggregation. This path
   requires the corresponding model and environment dependencies.

## Repository status

This is a local release candidate, not yet the public anonymous repository.
Compact final results and the final pipeline code have been staged. Full
trajectory and judge-output bundles remain outside Git until licensing,
anonymization, and size checks are complete. See `docs/RELEASE_MANIFEST.md`.

## Layout

```text
configs/                 portable configuration templates
src/halluciaction/       final evaluation pipeline
scripts/                  paper table and figure reproduction
data/derived/             per-trajectory HAR and experiment manifests
data/human_validation/    released human annotations
data/rq3/                 failure-taxonomy data and codebook
data/fixtures/            small end-to-end test fixture (pending)
artifacts/                generated paper figures and tables
docs/                     release, data, and anonymization documentation
tests/                    metric and fixture tests (pending)
```

## Quick reproduction

The exact clean-environment commands will be frozen after the release data
bundle is finalized. The main aggregation entry point is currently:

```bash
python scripts/make_har_main.py \
  --appworld-csv data/derived/har_trajectories_appworld.csv \
  --odoo-csv data/derived/har_trajectories_odoo.csv
```

## Data availability

Compact derived data are included in this repository. Full trajectories and
judge outputs will be distributed as a versioned data bundle with checksums;
AppWorld-derived materials are released only to the extent permitted by the
upstream license.

## License

No license has been selected yet. Code and data licenses must be added before
public release, with upstream AppWorld and Odoo terms documented separately.
