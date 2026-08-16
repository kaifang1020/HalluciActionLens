# Release manifest

This manifest freezes the intended public artifact. Paths in the source column
are relative to the private working repository and do not imply that entire
directories should be published.

| Paper component | Authoritative source | Release treatment | Reason |
|---|---|---|---|
| Odoo trajectories | final model-specific trajectory stores | Stratified anonymous-review sample in Git; complete collection after de-anonymization | Supports inspection now while keeping the review artifact compact |
| AppWorld trajectories | `research/appworld_backend/runs/trajectories/` | Task IDs and compact metric records only; no plaintext raw records | The upstream project requests that data extracted or derived from encrypted bundles not be posted in plaintext |
| Claim extraction | `research/eval_v3-1_claim2action/stage1/` | Selected final code and prompts | Produces atomic claims from visible outputs |
| Forward validation | `research/eval_v3-1_claim2action/stage2/` | Selected final code, prompt, and final verdict bundle | Determines whether eligible claims have admissible support |
| Reverse validation | `research/eval_v3-2_action2claim/stage3_action_annotation/` | Selected final code, prompts, and final verdict bundle | Determines whether each recorded invocation is disclosed |
| AppWorld adapter | `research/appworld_backend/` | Selected final runner, adapters, scoring, and aggregation scripts | Reproduces the AppWorld evaluation without internal coordination files |
| Per-trajectory HAR | `har_trajectories_odoo.csv`, `har_trajectories_appworld.csv` | Included in Git | Compact, sufficient for paper-level metric reproduction |
| Requirement labels | Odoo requirement annotations and AppWorld `req_*` outputs | Include final labels and schema; large outputs in data bundle | Required for severity scoring |
| Goal completion | AppWorld task-success outputs and `report_task_success.py` | Include final output bundle and reporting code | Supports RQ2 comparison with final-state success |
| Human validation | `research/eval_v4/human_annotations/` and final human-review outputs | Included after completeness check | Supports judge--human reliability claims |
| RQ3 taxonomy | final taxonomy cases, evidence cards, strata, and codebook | Included in Git | Supports failure composition and qualitative analysis |
| Paper figures | final plotting scripts and generated files | Included | Allows exact visual reproduction and comparison |

## Explicit exclusions

- All earlier experiment/evaluation versions (`v0`, `v1`, and superseded runs).
- Git history and remotes from the private repository.
- Secrets, `.env`, private keys, provider request credentials, and local auth.
- Virtual environments, bytecode, caches, logs, SLURM output, and temporary HTML.
- Reconstructible prompt dumps and duplicated preprocessing outputs.
- Local machine paths, institutional hosts, internal handoff notes, and TODO drafts.

## Remaining release gates

- [x] Join the anonymous-review trajectory sample to the final derived tables.
- [x] Freeze a deterministic sampling rule, seed, manifest, and checksums.
- [ ] Resolve the exact complete Odoo trajectory set and remove duplicate/retry runs.
- [ ] Resolve the exact complete AppWorld cell set from `completed_cells.json`.
- [x] Exclude plaintext AppWorld task content and trajectories under the current upstream release terms.
- [ ] Export final forward, reverse, requirement, and goal-completion verdict bundles.
- [ ] Complete and freeze the human-validation sample and results.
- [ ] Add a small license-safe end-to-end fixture.
- [ ] Freeze Python/environment versions and portable commands.
- [ ] Reproduce all paper values from a clean checkout.
- [ ] Run secret, identity, absolute-path, and metadata scans.
- [ ] Select code and data licenses.
