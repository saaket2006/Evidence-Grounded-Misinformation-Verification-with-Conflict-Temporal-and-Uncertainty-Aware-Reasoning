"""TDD regression tests for Phase 3.3.2: Query Integrity & Pre-Rerank Passage Budgeting."""

import pytest

from src.claim_processing.decomposer import RuleBasedClaimDecomposer
from src.pipeline.schema import EvidencePassage
from src.reranking.cross_encoder import apply_passage_budget


# --- Task 1: Claim Decomposition & Query Integrity ---

def test_compound_subject_not_split():
    """Phase 3.3.1 failure: 'Emmanuelle Charpentier and Jennifer Doudna won...' must not split."""
    decomposer = RuleBasedClaimDecomposer(min_tokens_for_split=6)
    claim = "Emmanuelle Charpentier and Jennifer Doudna won the 2020 Nobel Prize in Chemistry."
    subclaims = decomposer.decompose(claim)
    assert len(subclaims) == 1
    assert "Emmanuelle Charpentier and Jennifer Doudna" in subclaims[0].text
    assert "2020 Nobel Prize" in subclaims[0].text


def test_conjoined_object_or_neither_nor_not_split():
    """Conjoined predicates/objects without two full clauses must remain intact."""
    decomposer = RuleBasedClaimDecomposer(min_tokens_for_split=6)
    claim = "A&E is available on both cable and satellite television."
    subclaims = decomposer.decompose(claim)
    assert len(subclaims) == 1
    assert "both cable and satellite" in subclaims[0].text


def test_pronoun_context_resolved_in_compound_claim():
    """Phase 3.3.1 failure: 'Roman Atwood was born... and he produces videos' must resolve 'he'."""
    decomposer = RuleBasedClaimDecomposer(min_tokens_for_split=6)
    claim = "Roman Atwood was born in Millersport, Ohio and he produces videos."
    subclaims = decomposer.decompose(claim)
    assert len(subclaims) == 2
    assert "Roman Atwood was born in Millersport, Ohio" in subclaims[0].text
    assert "Roman Atwood" in subclaims[1].text
    assert "produces videos" in subclaims[1].text
    assert not subclaims[1].text.lower().startswith("he ")


def test_semicolon_pronoun_resolved_to_subject():
    """Semicolon compound claim with pronoun resolves subject context."""
    decomposer = RuleBasedClaimDecomposer(min_tokens_for_split=4)
    claim = "Alan Turing was an English mathematician; he died in 1954."
    subclaims = decomposer.decompose(claim)
    assert len(subclaims) == 2
    assert "Alan Turing" in subclaims[1].text
    assert "died in 1954" in subclaims[1].text


def test_predicate_preserved_across_all_subclaims():
    """No subclaim may be a bare entity name without a predicate."""
    decomposer = RuleBasedClaimDecomposer(min_tokens_for_split=4)
    claims = [
        "Marie Curie and Pierre Curie discovered polonium in 1898.",
        "Apple and Microsoft are technology companies headquartered in the United States.",
        "The company launched its product in 2024 and generated $10 million in revenue.",
    ]
    for c in claims:
        subs = decomposer.decompose(c)
        for s in subs:
            # Every subclaim must have at least 3 words
            assert len(s.text.split()) >= 3, f"Corrupted short subclaim: {s.text!r}"


# --- Task 2: Pre-Reranking Passage Budgeting ---

def _make_passages(num_docs: int = 10, sents_per_doc: int = 15) -> list[EvidencePassage]:
    passages = []
    for d in range(num_docs):
        doc_id = f"doc_{d}"
        score = round(1.0 - d * 0.05, 4)
        for s in range(sents_per_doc):
            text = f"Sentence {s} of document {d} about general background."
            if d == 7 and s == 12:
                text = "The James Webb Space Telescope launched on an Ariane 5 rocket in December 2021."
            passages.append(
                EvidencePassage(
                    id=f"{doc_id}#s{s}",
                    doc_id=doc_id,
                    text=text,
                    source=f"Source {d}",
                    retrieval_score=score,
                )
            )
    return passages


def test_passage_budget_disabled_preserves_all():
    """When budget is None or <= 0, all passages are returned unchanged."""
    passages = _make_passages(5, 10)
    assert apply_passage_budget("test query", passages, max_passages=None) == passages
    assert apply_passage_budget("test query", passages, max_passages=0) == passages


def test_passage_budget_deterministic_and_bounded():
    """Budgeting enforces exact upper bound and is deterministic."""
    passages = _make_passages(10, 15)  # 150 passages
    query = "James Webb Space Telescope Ariane 5"
    b1 = apply_passage_budget(query, passages, max_passages=40)
    b2 = apply_passage_budget(query, passages, max_passages=40)
    assert len(b1) == 40
    assert [p.id for p in b1] == [p.id for p in b2]


def test_passage_budget_preserves_document_coverage_and_metadata():
    """Every retrieved document gets representation and relevant sentences are retained."""
    passages = _make_passages(10, 15)  # 150 passages
    query = "James Webb Space Telescope Ariane 5 rocket"
    budgeted = apply_passage_budget(query, passages, max_passages=40)

    # All 10 documents should still be represented within budget=40
    doc_ids = {p.doc_id for p in budgeted}
    assert len(doc_ids) == 10

    # The specific query-relevant sentence in doc_7#s12 must be preserved
    assert any(p.id == "doc_7#s12" for p in budgeted)

    # Metadata intact
    for p in budgeted:
        assert p.doc_id is not None
        assert p.id.startswith(p.doc_id)
        assert p.source is not None
        assert p.retrieval_score > 0.0


def test_original_claim_preserved_as_retrieval_query_for_compound_claims(monkeypatch):
    """Even when valid subclaims are generated, the original claim is also queried."""
    from src.pipeline.verifier import MisinformationVerifier

    verifier = MisinformationVerifier(config_path="default")
    seen_queries = []

    def fake_retrieve(query: str):
        seen_queries.append(query)
        return []

    monkeypatch.setattr(verifier, "_retrieve_candidates", fake_retrieve)
    claim = "Roman Atwood was born in Millersport, Ohio and he produces videos."
    verifier.verify(claim)

    assert claim in seen_queries
    assert any("Roman Atwood produces videos." in q for q in seen_queries)


def test_full_pipeline_compatibility_with_and_without_budget():
    """Full MisinformationVerifier pipeline works identically on Verdict with budgeting."""
    from src.pipeline.verifier import MisinformationVerifier
    from src.utils.config import load_config

    cfg_unrestricted = load_config("default")
    cfg_unrestricted["reranking"]["max_passages_for_rerank"] = None
    cfg_budgeted = load_config("default")
    cfg_budgeted["reranking"]["max_passages_for_rerank"] = 60

    v_unrestricted = MisinformationVerifier(config=cfg_unrestricted)
    v_budgeted = MisinformationVerifier(config=cfg_budgeted)

    claim = "Vaccines cause autism."
    r1 = v_unrestricted.verify(claim)
    r2 = v_budgeted.verify(claim)

    assert r1.verdict == r2.verdict
    assert len(r1.evidence) == 5
    assert len(r2.evidence) == 5


def test_default_and_controlled_configs_disable_budget_by_default():
    """Both registered configs load with max_passages_for_rerank=None by default."""
    from src.pipeline.verifier import MisinformationVerifier
    from src.utils.config import load_config

    for name in ("default", "controlled"):
        cfg = load_config(name)
        assert cfg["reranking"]["max_passages_for_rerank"] is None
        v = MisinformationVerifier(config_path=name)
        assert v.reranker is not None
        assert v.reranker.max_passages is None


def test_explicit_positive_budget_accepted_and_null_skips_truncation(monkeypatch):
    """Explicit positive integer budget is accepted, while null sends all passages to reranker."""
    from src.pipeline.verifier import MisinformationVerifier
    from src.reranking.cross_encoder import CrossEncoderReranker
    from src.utils.config import load_config, validate_config_schema

    cfg_pos = load_config("default")
    cfg_pos["reranking"]["max_passages_for_rerank"] = 60
    validated = validate_config_schema(cfg_pos)
    assert validated["reranking"]["max_passages_for_rerank"] == 60
    v_pos = MisinformationVerifier(config=validated)
    assert v_pos.reranker.max_passages == 60

    # Verify max_passages=None passes all 150 passages to CrossEncoder.predict without truncation
    passages = _make_passages(10, 15)
    reranker = CrossEncoderReranker(max_passages=None, use_shared_cache=False)

    seen_pair_counts = []

    class FakeModel:
        def predict(self, pairs, show_progress_bar=False):
            seen_pair_counts.append(len(pairs))
            return [0.1 * (i == 0) for i in range(len(pairs))]

    monkeypatch.setattr(reranker, "_ensure_model", lambda: FakeModel())
    out = reranker.rerank("James Webb", passages, top_k=5)
    assert seen_pair_counts == [150]
    assert len(out) == 5


