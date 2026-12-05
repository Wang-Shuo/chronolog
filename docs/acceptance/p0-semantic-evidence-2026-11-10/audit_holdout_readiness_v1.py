"""Audit v2 eligibility without selecting, ranking, or displaying unseen cards.

The initial run records omitted known evidence in the development registry, with
an exact backup. --check recomputes the report without changing any input/output.
Only declared evidence subsets and model input fields supply exclusion IDs; the
original population and full-corpus fingerprint ledgers are never exclusions.
"""
from __future__ import annotations

import argparse
import ast
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re

import frontmatter
import yaml

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = Path(__file__).resolve().parent
OUTPUT = EVIDENCE / "independent-evaluation-readiness-v1"
REGISTRY = EVIDENCE / "development-exclusions-v2.json"
POPULATION = ROOT / "_pipeline/p0-20261110/before-cards.json"
ID_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*-\d{4}-\d{2}-\d{2}-[a-f0-9]{6,}")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def encoded(data: object) -> bytes:
    return (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from strings(key)
            yield from strings(item)


def normalize_quote(value: str) -> str:
    return " ".join(value.split()).casefold()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.check and OUTPUT.exists():
        raise SystemExit("Evidence directory exists; use --check or a new version.")
    population = json.loads(POPULATION.read_text())
    by_id = {row["card_id"]: row for row in population}
    assert len(by_id) == len(population)
    known = set(by_id)
    sources = {}
    memberships = defaultdict(set)
    resolved_paths = {}

    def add_source(path: Path, ids: set[str], method: str) -> None:
        name = str(path.relative_to(ROOT))
        assert ids <= known
        assert name not in sources
        sources[name] = {
            "sha256": sha(path.read_bytes()), "method": method,
            "archive_ids": sorted(ids), "archive_id_count": len(ids),
        }
        for cid in ids:
            memberships[cid].add(name)

    def ids_in_text(path: Path) -> set[str]:
        return set(ID_PATTERN.findall(path.read_text())) & known

    def path_ids(path: Path) -> set[str]:
        result = set()
        for name in strings(json.loads(path.read_text())):
            if not (name.startswith("Changes/") and name.endswith(".md")):
                continue
            if name not in resolved_paths:
                target = ROOT / name
                assert target.is_file(), f"Missing previously reviewed path: {name}"
                post = frontmatter.load(target)
                cid = post.get("card_id")
                assert cid in known, f"Unmapped previously reviewed path: {name}"
                assert post.get("record", {}).get("card_id") == cid
                resolved_paths[name] = cid
            result.add(resolved_paths[name])
        return result

    primary = [
        ROOT / "_scripts/semantic_reviews.yaml",
        EVIDENCE / "semantic-calibration.json",
        EVIDENCE / "semantic-review-samples.json",
        EVIDENCE / "semantic-diagnostic-extensions.json",
        EVIDENCE / "confirmatory-sample.json",
        EVIDENCE / "original-six.json",
    ]
    for path in primary:
        add_source(path, ids_in_text(path), "literal archive IDs in declared reviewed subset")
    latest = ROOT / "docs/review-2026-11-10/latest-samples.json"
    add_source(latest, path_ids(latest), "resolve archived review file paths to stable card IDs")
    assert sources[str(latest.relative_to(ROOT))]["archive_id_count"] == 90
    protocol_ids_without_registry = set(memberships)

    quotes = defaultdict(set)
    for card in population:
        for evidence in card["evidence"]:
            text = normalize_quote(evidence["quote"])
            if len(text) >= 24:
                quotes[text].add(card["card_id"])
    fixture_ids = set()
    fixture_quote_ids = set()
    for path in sorted((ROOT / "tests").rglob("*")):
        if not path.is_file() or path.suffix not in {".py", ".json", ".yaml", ".yml"}:
            continue
        text = path.read_text()
        ids = ids_in_text(path)
        fixture_ids.update(ids)
        if path.suffix == ".py":
            values = [node.value for node in ast.walk(ast.parse(text))
                      if isinstance(node, ast.Constant) and isinstance(node.value, str)]
        else:
            data = json.loads(text) if path.suffix == ".json" else yaml.safe_load(text)
            values = list(strings(data))
            if path.suffix == ".json":
                ids.update(path_ids(path))
        protocol_ids_without_registry.update(ids)
        quote_ids = set()
        for value in values:
            for item in [value, *value.splitlines()]:
                quote_ids.update(quotes.get(normalize_quote(item), set()))
        fixture_quote_ids.update(quote_ids)
        add_source(path, ids | quote_ids,
                   "literal IDs, referenced paths, and exact complete-quote/line matches; whitespace/case normalized")

    supplementary_paths = [
        ROOT / "docs/review-2026-11-10/content-flags.json",
        ROOT / "docs/review-2026-11-10/duplicate-candidates.json",
    ]
    for path in supplementary_paths:
        add_source(path, path_ids(path), "conservative exclusion of archived original-review evidence subset")
    capability = ROOT / "_scripts/capability_reviews.yaml"
    add_source(capability, ids_in_text(capability), "reviewed and rejected capability-node IDs")

    expanded = json.loads((ROOT / "_pipeline/semantic-lab/expanded-training-v1/manifest.json").read_text())
    synthetic_ids = {row["card_id"] for row in expanded["training_inputs"] if row["kind"] == "synthetic"}
    model_ids = set()
    model_files = 0
    for tree in [ROOT / "_pipeline/semantic-lab", EVIDENCE]:
        for path in sorted(tree.rglob("*.json")):
            if OUTPUT in path.parents or any(part in {"venv", ".venv", "site-packages", "models"} for part in path.parts):
                continue
            if not (path.name.endswith("manifest.json") or path.name.endswith("inputs.json")):
                continue
            if path.stat().st_size > 20_000_000:
                raise AssertionError(f"Inspect oversized possible input manifest separately: {path}")
            data = json.loads(path.read_text())
            if not isinstance(data, dict):
                continue
            rows = [row for key in ["training_inputs", "inputs", "removed_training_rows"]
                    if isinstance(data.get(key), list)
                    for row in data.get(key, []) if isinstance(row, dict) and "card_id" in row]
            ids = {row["card_id"] for row in rows}
            if not ids:
                continue
            assert ids - known <= synthetic_ids, f"Unaccounted model input IDs: {path}"
            model_ids.update(ids & known)
            model_files += 1
            add_source(path, ids & known,
                       "only training_inputs/inputs/removed_training_rows card_id fields; synthetic records excluded")

    registry_before = json.loads((OUTPUT / "development-exclusions-before.json").read_text()) if args.check else json.loads(REGISTRY.read_text())
    before_ids = {row["card_id"] for row in registry_before["records"]}
    assert len(before_ids) == len(registry_before["records"])
    assert before_ids <= known
    protocol_ids_before = protocol_ids_without_registry | before_ids
    primary_union = set().union(*(set(sources[str(p.relative_to(ROOT))]["archive_ids"]) for p in primary)) | before_ids
    latest_ids = set(sources[str(latest.relative_to(ROOT))]["archive_ids"])
    # Supplementary exposure needs to enter the protocol's named registry. Also
    # persist path-only samples/fixtures defensively for ID-only consumers.
    additional = (set(memberships) - primary_union) - before_ids
    additions = [{
        "card_id": cid,
        "reason": "Known evidence accounted for by independent-evaluation readiness audit v1; never an unseen v2 case.",
        "exposure_sources": sorted(memberships[cid]),
    } for cid in sorted(additional)]
    expected_registry = {**registry_before, "records": [*registry_before["records"], *additions]}
    if args.check:
        assert json.loads(REGISTRY.read_text()) == expected_registry
    else:
        OUTPUT.mkdir()
        (OUTPUT / "development-exclusions-before.json").write_bytes(REGISTRY.read_bytes())
        REGISTRY.write_text(json.dumps(expected_registry, ensure_ascii=False, indent=2) + "\n")
    add_source(REGISTRY, {row["card_id"] for row in expected_registry["records"]},
               "explicit development exclusions, including supplemental known evidence registered by this audit")
    excluded = set(memberships)
    ordinary = [row for row in population if row.get("kind") != "digest"]
    groups = defaultdict(list)
    for row in ordinary:
        groups[row["product"]].append(row)
    assert len(groups) == 45
    strata = []
    for product, cards in sorted(groups.items()):
        cards.sort(key=lambda row: (row["date"], row["card_id"]))
        half = len(cards) // 2
        for period, rows in [("earlier", cards[:half]), ("later", cards[half:])]:
            eligible = sum(row["card_id"] not in excluded for row in rows)
            strata.append({
                "product": product, "period": period, "original_count": len(rows),
                "excluded_count": len(rows) - eligible, "eligible_count": eligible,
                "required_count": 2, "quota_possible": eligible >= 2,
                "eligible_with_protocol_id_path_sources_before": sum(row["card_id"] not in protocol_ids_before for row in rows),
            })
    exclusion_snapshot = {"purpose": "Known/used archive IDs only; no future holdout selected.", "card_ids": sorted(excluded)}
    source_snapshot = {"sources": sources, "resolved_review_paths": resolved_paths}
    report = {
        "status": "design_constraint" if any(not s["quota_possible"] for s in strata) else "counts_sufficient_only",
        "new_holdout_selected": False, "selection_hashes_computed": False,
        "unseen_record_content_emitted": False, "classifier_frozen": False,
        "population_path": str(POPULATION.relative_to(ROOT)),
        "population_file_sha256": sha(POPULATION.read_bytes()),
        "protocol_sha256": sha((EVIDENCE / "evaluation-protocol-v2.json").read_bytes()),
        "audit_script_sha256": sha(Path(__file__).read_bytes()),
        "complete_exclusion_snapshot_sha256": sha(encoded(exclusion_snapshot)),
        "source_manifest_sha256": sha(encoded(source_snapshot)),
        "registry_before_sha256": sha((OUTPUT / "development-exclusions-before.json").read_bytes()),
        "registry_after_sha256": sha(REGISTRY.read_bytes()),
        "population_archive_count": len(population), "ordinary_population_count": len(ordinary),
        "product_count": len(groups), "stratum_count": len(strata),
        "excluded_archive_count": len(excluded),
        "excluded_ordinary_count": sum(row["card_id"] in excluded for row in ordinary),
        "eligible_ordinary_count": sum(s["eligible_count"] for s in strata),
        "planned_sample_size": 180,
        "maximum_draw_count_with_current_stratum_caps": sum(min(2, s["eligible_count"]) for s in strata),
        "registry_additions": len(additions),
        "path_only_latest_samples_missing_from_primary_id_sources": len(latest_ids - primary_union),
        "regression_literal_ids_additional_to_primary_and_latest": len(fixture_ids - primary_union - latest_ids),
        "model_input_manifest_count": model_files, "model_archive_input_ids": len(model_ids),
        "synthetic_training_ids_not_in_archive_population": len(synthetic_ids),
        "strata": strata, "deficient_strata": [s for s in strata if not s["quota_possible"]],
        "limits": [
            "This is an eligibility audit, not accuracy evaluation, a selected sample, or a classifier freeze.",
            "No sampling seed is used and no selection hashes are computed; eligible card IDs/content are not output.",
            "The original non-digest population includes subsequently retired records; active-card filtering is not used.",
            "Exclusion coverage is checked against declared persisted evidence and literal/complete-quote fixture matches; unrecorded manual exposure or paraphrases cannot be ruled out.",
            "Source-release and semantic near-duplicate independence are not guaranteed by this card-ID-based protocol.",
            "A reduced sample or redistribution would change the predeclared 180-case design; do not silently substitute cases.",
        ],
    }
    artifacts = {
        "exclusion-ids.json": exclusion_snapshot,
        "source-manifest.json": source_snapshot,
        "registry-additions.json": {"records": additions},
        "report.json": report,
    }
    for name, data in artifacts.items():
        payload = encoded(data)
        if args.check:
            assert (OUTPUT / name).read_bytes() == payload, f"Changed audit output: {name}"
        else:
            (OUTPUT / name).write_bytes(payload)
    print(json.dumps({key: report[key] for key in [
        "status", "ordinary_population_count", "excluded_archive_count", "excluded_ordinary_count",
        "eligible_ordinary_count", "registry_additions", "model_input_manifest_count",
        "maximum_draw_count_with_current_stratum_caps", "deficient_strata", "new_holdout_selected",
    ]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
