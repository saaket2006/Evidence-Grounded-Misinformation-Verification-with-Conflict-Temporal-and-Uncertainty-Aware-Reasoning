"""Tests for Phase 3.3.4 expanded corpus construction and alias-aware evaluation."""

import json
from pathlib import Path
import pytest

from src.evaluation.metrics import canonicalize_doc_ids, compute_retrieval_metrics
from src.retrieval.corpus import CorpusManager
from src.utils.config import load_config


def test_canonicalize_doc_ids_preserves_order_and_deduplicates():
    alias_map = {
        "wiki_nrg_recording_studios": "wiki_nrg_recording_studios",
        "wiki_jay_baumgardner": "wiki_nrg_recording_studios",
        "wiki_janelle_monáe": "wiki_janelle_monae",
    }
    raw = ["wiki_jay_baumgardner", "wiki_nrg_recording_studios", "wiki_janelle_monáe", "wiki_other"]
    assert canonicalize_doc_ids(raw, alias_map) == [
        "wiki_nrg_recording_studios",
        "wiki_janelle_monae",
        "wiki_other",
    ]


def test_alias_aware_evaluation_matches_duplicate_pageid_and_unicode_and_redirect():
    alias_map = {
        "wiki_nrg_recording_studios": "wiki_nrg_recording_studios",
        "wiki_jay_baumgardner": "wiki_nrg_recording_studios",
        "wiki_janelle_monae": "wiki_janelle_monae",
        "wiki_janelle_monáe": "wiki_janelle_monae",
        "wiki_republic_of_macedonia": "wiki_republic_of_macedonia",
    }
    # Gold cites Jay Baumgardner, retrieved has canonical NRG Recording Studios -> must match!
    # Gold cites both NRG and Jay Baumgardner in one set -> deduplicates to 1 canonical doc (no double counting)!
    gold = [
        [["wiki_jay_baumgardner", "wiki_nrg_recording_studios"]],
        [["wiki_janelle_monáe"]],
        [["wiki_republic_of_macedonia"]],
    ]
    retrieved = [
        ["wiki_nrg_recording_studios", "wiki_other"],
        ["wiki_janelle_monae"],
        ["wiki_republic_of_macedonia"],
    ]

    # With alias-aware evaluation disabled (default), Jay Baumgardner & Janelle Monáe miss
    default_metrics = compute_retrieval_metrics(gold, retrieved, k=5)
    assert default_metrics["recall@5"] < 1.0

    # With alias-aware evaluation enabled, all 3 match cleanly and never double-count
    alias_metrics = compute_retrieval_metrics(gold, retrieved, k=5, alias_to_canonical=alias_map)
    assert alias_metrics["recall@5"] == 1.0
    assert alias_metrics["mrr"] == 1.0


def test_expanded_config_and_corpus_manager_compatibility():
    cfg = load_config("expanded")
    corpus_path = Path(cfg["retrieval"]["corpus_path"])
    assert corpus_path.exists()

    cm = CorpusManager(corpus_path)
    assert len(cm) == 982
    alias_map = cm.get_alias_to_canonical()
    assert alias_map.get("wiki_jay_baumgardner") == "wiki_nrg_recording_studios"
    assert alias_map.get("wiki_nrg_recording_studios") == "wiki_nrg_recording_studios"

    passage = cm.to_evidence_passage("wiki_nrg_recording_studios", score=0.9)
    assert passage is not None
    assert passage.doc_id == "wiki_nrg_recording_studios"
    assert passage.text
