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

## Anonymous-review trajectory sample

`data/release_sample/` contains a 92-item evaluation sample: 40 complete raw
trajectories from Odoo and 52 task-ID/metric records from AppWorld. The sample covers both environments, all evaluated
models, all five released gap profiles, all ten Odoo domains, and all ten
AppWorld applications. Selection is deterministic (seed `20260817`): up to two
records are drawn from every nonempty environment x model x gap-profile
stratum, followed by deterministic supplementation for any uncovered domain or
application. The manifest records the selected stratum and whether a row was a
coverage supplement.

Each selected item is paired with a compact JSON record copied from the released
trajectory-level metric table. These records expose the joined counts,
directional verdicts, HAR values, and severity labels. Raw AppWorld records are
not included because the upstream project requests that data extracted or
derived from its encrypted bundles not be posted in plaintext. These compact
records are not substitutes for the full claim- and invocation-level judge
transcripts, which will be released for Odoo after de-anonymization.

## Privacy and sensitivity

Released files are scanned for author identifiers, credentials, private local
paths, hostnames, and provider metadata. AppWorld raw records are excluded from
the public sample. Odoo task entities are synthetic benchmark fixtures rather
than real users or organizations.

## Known limitations

- A combined HAR value is defined only where both relevant directional terms
  are defined; directional aggregates may therefore use different subsets.
- Released judge outputs inherit errors from the automated judge.
- AppWorld redistribution is constrained by its upstream terms.
- Human-validation materials are not release-complete at this staging point.
- The anonymous-review sample is stratified for inspection and is not intended
  to estimate corpus prevalence; prevalence estimates use the complete derived
  tables.
