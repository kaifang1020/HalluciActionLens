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

This anonymous-review release includes the final pipeline code, complete
trajectory-level derived results, and a deterministic stratified review sample.
The sample includes 40 complete Odoo trajectories and 52 AppWorld task-level
evaluation records without upstream benchmark contents. The complete raw
trajectory and claim-/invocation-level judge-output collections will be
released upon de-anonymization. See `docs/RELEASE_MANIFEST.md`.

## Layout

```text
configs/                 portable configuration templates
src/halluciaction/       final evaluation pipeline
scripts/                  paper table and figure reproduction
data/derived/             per-trajectory HAR and experiment manifests
data/release_sample/      stratified raw trajectories and evaluation records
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

The complete trajectory-level derived tables underlying the aggregate analyses
are included under `data/derived/`. For anonymous review,
`data/release_sample/` additionally provides 40 complete Odoo trajectory
records and a 92-item cross-environment sample of joined trajectory-level
evaluation outputs. The sample spans both environments, all five evaluated models, the forward-only,
reverse-only, bidirectional, severe, and clean profiles, all ten Odoo domains,
and all ten AppWorld applications.

The sample is generated with seed `20260817`, selecting up to two trajectories
per nonempty environment x model x gap-profile stratum and then adding a
deterministic coverage example for any otherwise-unrepresented domain or
application. `data/release_sample/sample_manifest.csv` records every selection,
its stratum, metrics, paths, and checksum. The procedure can be audited or
rerun with:

```bash
python scripts/build_release_sample.py \
  --source-root /path/to/private/full-artifact
```

The review release supports inspection of the raw-trajectory-to-metric chain
for the released Odoo records and exact reproduction of aggregate analyses from
the complete derived tables. AppWorld raw records are omitted because the
upstream project asks users not to post plaintext data extracted or derived
from its encrypted bundles; the manifest instead releases task IDs, strata, and
metrics. The artifact does not regenerate the complete derived tables from all
raw trajectories during anonymous review. Complete Odoo raw trajectories and
claim-/invocation-level judge outputs will be released upon de-anonymization.
AppWorld raw records require separate upstream redistribution permission.

## License

No license has been selected yet. Code and data licenses must be added before
public release, with upstream AppWorld and Odoo terms documented separately.
