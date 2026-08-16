# Anonymous-review trajectory sample

This directory contains a deterministic, stratified review sample. It releases
complete Odoo execution trajectories and joined trajectory-level evaluation
records for both environments.

## Contents

- `trajectories/odoo/`: sanitized Odoo trajectory JSON grouped by model.
- `judge_outputs/trajectory_metrics/`: the corresponding released metric row
  as JSON, including directional and severity judgments.
- `sample_manifest.csv`: one row per released trajectory, with the selection
  stratum, public paths, metrics, and trajectory SHA-256.
- `sample_summary.json`: sample size and coverage summary.

The sample is drawn with seed `20260817`. Up to two examples are selected from
each nonempty environment x model x gap-profile stratum. A deterministic
supplement is then added for any domain or application absent from the initial
draw. The sample is designed for broad inspection, not prevalence estimation.

The 52 selected AppWorld items appear in the manifest and evaluation directory,
but their raw trajectories are not included. The [official AppWorld release
disclaimer](https://github.com/StonyBrookNLP/appworld#-release-disclaimer)
requests that data extracted or derived from its encrypted bundles not be
posted in plaintext. Reviewers can obtain the upstream benchmark through the
official distribution and use the released task IDs to identify the selected
tasks.

The `judge_outputs` directory contains joined trajectory-level outputs, not the
full claim- and invocation-level judge transcripts. The latter will accompany
the complete Odoo raw-data release after de-anonymization; AppWorld raw records
require separate upstream redistribution permission.
