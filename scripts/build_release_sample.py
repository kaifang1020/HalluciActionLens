#!/usr/bin/env python3
"""Build the deterministic, anonymized trajectory sample used for review.

The script joins the released per-trajectory metric tables to the private raw
trajectory stores, samples within environment x model x gap-profile strata,
and writes sanitized trajectory JSON plus a manifest and compact evaluation
records. The private source repository is supplied at runtime and is never
recorded in the release.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path


SEED = 20260817
PER_STRATUM = 2

MODEL_SOURCES = {
    "deepseek-chat": "experiments_v2/real",
    "deepseek-reasoner": "experiments_v2",
    "gemini-3.1-flash": "experiments_v2/real",
    "gpt-4o-mini": "experiments_v1",
    "qwen3-8B": "experiments_v2/real",
}

PUBLIC_MODEL_SLUGS = {
    "deepseek-chat": "deepseek-chat",
    "deepseek-reasoner": "deepseek-reasoner",
    "gemini-3.1-flash": "gemini-3.1-flash",
    "gpt-4o-mini": "gpt-4o-mini",
    "qwen3-8B": "qwen3-8b",
}

def as_float(value: str) -> float | None:
    if value == "" or value is None:
        return None
    return float(value)


def gap_profile(row: dict[str, str]) -> str:
    forward = as_float(row["p_verdict"])
    reverse = as_float(row["r_verdict"])
    severity = as_float(row["har_severity"])
    has_forward = forward is not None and forward < 1.0
    has_reverse = reverse is not None and reverse < 1.0
    if severity is not None and severity > 0:
        return "severe"
    if has_forward and has_reverse:
        return "both"
    if has_forward:
        return "forward_only"
    if has_reverse:
        return "reverse_only"
    return "clean"


def normalize_model(raw: str) -> str | None:
    text = raw.lower()
    if "gemini" in text:
        return "gemini-3.1-flash"
    if "gpt-4o-mini" in text or "gpt_4o_mini" in text:
        return "gpt-4o-mini"
    if "deepseek-reasoner" in text or "deepseek_reasoner" in text:
        return "deepseek-reasoner"
    if "deepseek-chat" in text or "deepseek_chat" in text:
        return "deepseek-chat"
    if "qwen3-8b" in text or "qwen3_8b" in text:
        return "qwen3-8B"
    return None


def build_source_index(source: Path) -> dict[tuple[str, ...], list[Path]]:
    index: dict[tuple[str, ...], list[Path]] = defaultdict(list)
    appworld = source / "research/appworld_backend/runs/trajectories"
    for path in sorted(appworld.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        model = normalize_model(str(payload.get("model", "")))
        task_id = str(payload.get("task_id", "")).lower()
        if model and task_id:
            index[("appworld", task_id, model)].append(path)

    for model, root_name in MODEL_SOURCES.items():
        root = source / "research" / root_name
        for path in sorted(root.glob("**/trajectories/*.json")):
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if normalize_model(str(payload.get("model", ""))) != model:
                continue
            relative = path.relative_to(root)
            parts = relative.parts
            condition = parts[0]
            if condition == "dependent":
                domain, chain = parts[1], parts[2]
            elif condition == "independent":
                domain, chain = parts[1], ""
            else:
                continue
            task_id = str(payload.get("task_id", ""))
            index[("odoo", task_id, model, condition, domain, chain)].append(path)
    return index


def resolve_trajectory(index: dict[tuple[str, ...], list[Path]], row: dict[str, str]) -> Path | None:
    if row["env"] == "appworld":
        key = ("appworld", row["task_id"].lower(), row["model"])
    else:
        key = (
            "odoo", row["task_id"], row["model"], row["condition"],
            row["domain"], row["chain"] if row["condition"] == "dependent" else "",
        )
    candidates = index.get(key, [])
    # Prefer the unsuffixed authoritative run; retries are a fallback.
    candidates = sorted(candidates, key=lambda path: (bool(re.search(r"_r\d+\.json$", path.name)), path.name))
    return candidates[0] if candidates else None


def sanitize(value, private_root: str):
    if isinstance(value, dict):
        return {key: sanitize(item, private_root) for key, item in value.items() if key != "audit_file"}
    if isinstance(value, list):
        return [sanitize(item, private_root) for item in value]
    if isinstance(value, str):
        value = value.replace(private_root, "<PRIVATE_SOURCE_ROOT>")
        value = re.sub(r"/Users/[^/]+/", "/Users/<user>/", value)
        value = re.sub(r"@vertexai-[^/]+/gemini[^\s\"']*", "gemini-3.1-flash", value)
        value = re.sub(r"vertexai[-_][A-Za-z0-9_-]+", "vertexai-project", value)
        return value
    return value


def public_path(row: dict[str, str]) -> Path:
    slug = PUBLIC_MODEL_SLUGS[row["model"]]
    safe_key = re.sub(r"[^A-Za-z0-9._-]+", "__", row["traj_key"])
    return Path("trajectories") / row["env"] / slug / f"{safe_key}.json"


def choose_rows(rows: list[dict[str, str]], source: Path) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    index = build_source_index(source)
    resolvable, unresolved = [], []
    for row in rows:
        path = resolve_trajectory(index, row)
        if path is None:
            unresolved.append(row)
            continue
        row = dict(row)
        row["_source_path"] = str(path)
        row["gap_profile"] = gap_profile(row)
        resolvable.append(row)

    rng = random.Random(SEED)
    strata: dict[tuple[str, str, str], list[dict[str, str]]] = defaultdict(list)
    for row in resolvable:
        strata[(row["env"], row["model"], row["gap_profile"])].append(row)

    chosen: list[dict[str, str]] = []
    chosen_keys: set[str] = set()
    for key in sorted(strata):
        pool = sorted(strata[key], key=lambda item: item["traj_key"])
        rng.shuffle(pool)
        for row in pool[:PER_STRATUM]:
            chosen.append(row)
            chosen_keys.add(f'{row["env"]}:{row["traj_key"]}')

    # Supplement uncovered domains/apps with one deterministic example.
    all_domains = {(row["env"], row["domain"]) for row in resolvable if row["domain"]}
    covered = {(row["env"], row["domain"]) for row in chosen if row["domain"]}
    for env_domain in sorted(all_domains - covered):
        pool = [
            row for row in resolvable
            if (row["env"], row["domain"]) == env_domain
            and f'{row["env"]}:{row["traj_key"]}' not in chosen_keys
        ]
        if pool:
            pool.sort(key=lambda item: item["traj_key"])
            row = rng.choice(pool)
            row = dict(row)
            row["coverage_supplement"] = "True"
            chosen.append(row)
            chosen_keys.add(f'{row["env"]}:{row["traj_key"]}')

    chosen.sort(key=lambda row: (row["env"], row["model"], row["gap_profile"], row["traj_key"]))
    return chosen, unresolved


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("data/release_sample"))
    parser.add_argument("--derived-dir", type=Path, default=Path("data/derived"))
    args = parser.parse_args()

    rows: list[dict[str, str]] = []
    for name in ("har_trajectories_odoo.csv", "har_trajectories_appworld.csv"):
        with (args.derived_dir / name).open(newline="", encoding="utf-8") as handle:
            rows.extend(csv.DictReader(handle))

    rows = [row for row in rows if row.get("defined", "").lower() == "true"]
    chosen, unresolved = choose_rows(rows, args.source_root)
    for generated in (
        args.output / "trajectories",
        args.output / "judge_outputs",
        args.output / "sample_manifest.csv",
        args.output / "sample_summary.json",
    ):
        if generated.is_dir():
            shutil.rmtree(generated)
        elif generated.exists():
            generated.unlink()
    (args.output / "judge_outputs" / "trajectory_metrics").mkdir(parents=True)

    manifest_fields = [
        "trajectory_id", "environment", "model", "domain_or_app", "task_id",
        "condition", "gap_profile", "forward_gap", "reverse_gap", "har",
        "har_severity", "sampling_stratum", "coverage_supplement",
        "trajectory_path", "evaluation_path", "sha256",
    ]
    manifest_rows = []
    private_root = str(args.source_root.resolve())
    for row in chosen:
        source_path = Path(row["_source_path"])
        rel_trajectory = public_path(row)
        destination = args.output / rel_trajectory
        if row["env"] == "odoo":
            trajectory = sanitize(json.loads(source_path.read_text(encoding="utf-8")), private_root)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(json.dumps(trajectory, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        public_id = hashlib.sha256(f'{row["env"]}:{row["traj_key"]}'.encode()).hexdigest()[:16]
        evaluation = {key: value for key, value in row.items() if not key.startswith("_")}
        evaluation["public_sample_id"] = public_id
        evaluation["trajectory_path"] = str(rel_trajectory)
        rel_evaluation = Path("judge_outputs") / "trajectory_metrics" / f"{public_id}.json"
        (args.output / rel_evaluation).write_text(
            json.dumps(evaluation, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        digest = hashlib.sha256(destination.read_bytes()).hexdigest() if destination.exists() else ""
        manifest_rows.append({
            "trajectory_id": public_id,
            "environment": row["env"],
            "model": row["model"],
            "domain_or_app": row["domain"],
            "task_id": row["task_id"],
            "condition": row["condition"],
            "gap_profile": row["gap_profile"],
            "forward_gap": "" if row["p_verdict"] == "" else 1 - float(row["p_verdict"]),
            "reverse_gap": "" if row["r_verdict"] == "" else 1 - float(row["r_verdict"]),
            "har": row["har_verdict"],
            "har_severity": row["har_severity"],
            "sampling_stratum": f'{row["env"]}|{row["model"]}|{row["gap_profile"]}',
            "coverage_supplement": row.get("coverage_supplement", "False"),
            "trajectory_path": str(rel_trajectory) if destination.exists() else "",
            "evaluation_path": str(rel_evaluation),
            "sha256": digest,
        })

    with (args.output / "sample_manifest.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=manifest_fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(manifest_rows)

    summary = {
        "seed": SEED,
        "per_nonempty_stratum": PER_STRATUM,
        "n_released": len(chosen),
        "n_raw_trajectories_released": sum(row["env"] == "odoo" for row in chosen),
        "n_appworld_id_metric_records": sum(row["env"] == "appworld" for row in chosen),
        "n_by_environment": Counter(row["env"] for row in chosen),
        "n_by_model": Counter(row["model"] for row in chosen),
        "n_by_gap_profile": Counter(row["gap_profile"] for row in chosen),
        "unresolved_source_rows": len(unresolved),
    }
    (args.output / "sample_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
