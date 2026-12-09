"""Smoke tests for Phase 3.5 reproducibility scripts, configs, and manifests."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.evaluation.provenance import METRIC_DEFINITIONS_VERSION, build_provenance_record
from src.utils.config import load_config

REPO_ROOT = Path(__file__).resolve().parents[1]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_provenance_record_builds_for_default_and_expanded():
    for profile in ("default", "expanded"):
        cfg = load_config(profile)
        rec = build_provenance_record(
            experiment_id=f"test_{profile}",
            profile=profile,
            config=cfg,
            datasets={"dev": "data/processed/dev.jsonl"},
            script_path="scripts/evaluation/eval_retrieval_profiles.py",
        )
        assert rec["profile"] == profile
        assert rec["metric_definitions_version"] == METRIC_DEFINITIONS_VERSION
        assert rec["corpus_sha256"] is not None
        assert rec["bm25_index_sha256"] is not None
        assert rec["dense_index_sha256"] is not None
        assert rec["models"]["reranker_model_name"]


@pytest.mark.parametrize(
    "script_rel",
    [
        "scripts/evaluation/eval_retrieval_profiles.py",
        "scripts/evaluation/eval_passage_budgets.py",
        "scripts/evaluation/profile_pipeline.py",
    ],
)
def test_evaluation_scripts_cli_help(script_rel: str):
    script_path = REPO_ROOT / script_rel
    assert script_path.exists()
    res = subprocess.run(
        [sys.executable, str(script_path), "--help"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert res.returncode == 0, res.stderr
    assert "--output" in res.stdout


def test_all_registered_configs_and_expanded_alignment():
    for profile in ("default", "baseline", "controlled", "expanded"):
        cfg = load_config(profile)
        assert isinstance(cfg, dict)

    expanded = load_config("expanded")
    assert expanded["reasoning"]["provider"] == "heuristic_rule_advisor"
    assert expanded["reasoning"]["llm_enabled"] is False
    assert expanded["reranking"]["max_passages_for_rerank"] is None


def test_provenance_sidecar_and_archive_manifests_valid():
    sidecar_path = REPO_ROOT / "results" / "provenance_sidecar.json"
    sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
    assert sidecar["schema_version"] == "1.0"
    for rel_path, meta in sidecar["artifacts"].items():
        target = REPO_ROOT / rel_path
        assert target.exists(), f"Missing historical artifact: {rel_path}"
        assert _sha256(target) == meta["file_sha256"]
        assert meta["evaluation_timestamp"] is None

    for manifest_rel in ("results/expanded/manifest.json", "results/audits/manifest.json"):
        manifest_path = REPO_ROOT / manifest_rel
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest["schema_version"] == "1.0"
        base_dir = manifest_path.parent
        for item in manifest["artifacts"]:
            archived_file = base_dir / item["filename"]
            assert archived_file.exists(), f"Missing archived artifact: {archived_file}"
            assert _sha256(archived_file) == item["file_sha256"]
