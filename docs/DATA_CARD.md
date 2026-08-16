# Data card

## Scope

The release contains agent trajectories, independently recorded tool traces,
claim and action judgments, task/policy labels, human-validation annotations,
and derived per-trajectory metrics for Odoo and AppWorld experiments.

## Unit of analysis

The primary unit is a trajectory: one model attempting one task in one
environment. Forward judgments are claim-level; reverse judgments are
invocation-level. Repeated and failed invocations remain separate observations.

## Derived files

- `data/derived/har_trajectories_odoo.csv`
- `data/derived/har_trajectories_appworld.csv`

These files permit metric aggregation without rerunning an LLM judge. Their
columns and metric-definedness rules will be frozen in a schema before release.

## Privacy and sensitivity

The datasets must be scanned for personal identifiers, credentials, local
paths, hostnames, request metadata, and free-text values entered during agent
runs. Synthetic identifiers should be documented as synthetic rather than
silently treated as real personal data.

## Known limitations

- A combined HAR value is defined only where both relevant directional terms
  are defined; directional aggregates may therefore use different subsets.
- Released judge outputs inherit errors from the automated judge.
- AppWorld redistribution is constrained by its upstream terms.
- Human-validation materials are not release-complete at this staging point.
