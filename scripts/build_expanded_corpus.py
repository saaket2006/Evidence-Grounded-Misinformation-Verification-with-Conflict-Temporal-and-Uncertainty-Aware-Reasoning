"""Construct the expanded, deduplicated, leakage-free evidence corpus from a frozen snapshot."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import logging
from pathlib import Path
import re
import sys
import unicodedata
from typing import Any, Dict, List, Set

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.retrieval.integrity import compute_file_sha256

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)


def _slugify_title(title: str) -> str:
    clean = re.sub(r"[^\w\s-]", "", title.lower())
    return re.sub(r"[\s-]+", "_", clean).strip("_")


def _unicode_variant_doc_ids(decoded_title: str, base_doc_id: str) -> List[str]:
    """Return verified Unicode NFC/NFD slug variants of a FEVER decoded title."""
    variants: List[str] = []
    for form in ("NFC", "NFD"):
        norm_title = unicodedata.normalize(form, decoded_title)
        cand = f"wiki_{_slugify_title(norm_title)}"
        if cand != base_doc_id and cand not in variants:
            variants.append(cand)
    return variants


def build_expanded_corpus(
    snapshot_dir: Path,
    output_dir: Path,
) -> Dict[str, Any]:
    articles_path = snapshot_dir / "articles.jsonl"
    manifest_path = snapshot_dir / "manifest.json"
    unavail_path = snapshot_dir / "unavailable_titles.json"

    if not articles_path.exists() or not manifest_path.exists():
        raise FileNotFoundError(f"Snapshot artifacts missing in {snapshot_dir}")

    snap_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    snap_articles_sha = compute_file_sha256(articles_path)
    if snap_articles_sha != snap_manifest.get("aggregate_snapshot_sha256"):
        raise ValueError("Snapshot articles.jsonl SHA-256 does not match manifest.json.")

    unavailable = json.loads(unavail_path.read_text(encoding="utf-8")) if unavail_path.exists() else []

    raw_records: List[Dict[str, Any]] = []
    with open(articles_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                raw_records.append(json.loads(line))

    # Deterministic order by acquisition rank
    raw_records.sort(key=lambda r: (int(r["rank"]), r["raw_title"]))

    excluded_disambiguation: List[Dict[str, Any]] = []
    canonical_by_pageid: Dict[int, Dict[str, Any]] = {}
    aliases_by_pageid: Dict[int, List[str]] = {}
    deduplicated_duplicates: List[Dict[str, Any]] = []

    for rec in raw_records:
        if rec.get("is_disambiguation"):
            excluded_disambiguation.append({
                "rank": rec["rank"],
                "raw_title": rec["raw_title"],
                "doc_id": rec["doc_id"],
                "resolved_title": rec["resolved_title"],
                "pageid": rec["pageid"],
                "reason": "disambiguation_page",
            })
            continue

        pageid = int(rec["pageid"])
        doc_id = rec["doc_id"]
        candidate_aliases: List[str] = [doc_id]
        candidate_aliases.extend(_unicode_variant_doc_ids(rec["decoded_title"], doc_id))
        if rec.get("redirected_from"):
            redir_id = f"wiki_{_slugify_title(rec['redirected_from'])}"
            if redir_id not in candidate_aliases:
                candidate_aliases.append(redir_id)

        if pageid not in canonical_by_pageid:
            canonical_by_pageid[pageid] = rec
            aliases_by_pageid[pageid] = list(dict.fromkeys(candidate_aliases))
        else:
            primary = canonical_by_pageid[pageid]
            for a in candidate_aliases:
                if a not in aliases_by_pageid[pageid]:
                    aliases_by_pageid[pageid].append(a)
            deduplicated_duplicates.append({
                "duplicate_rank": rec["rank"],
                "duplicate_raw_title": rec["raw_title"],
                "duplicate_doc_id": doc_id,
                "canonical_doc_id": primary["doc_id"],
                "pageid": pageid,
                "resolved_title": rec["resolved_title"],
                "reason": "duplicate_pageid",
            })

    output_dir.mkdir(parents=True, exist_ok=True)
    corpus_path = output_dir / "corpus.jsonl"

    corpus_docs: List[Dict[str, Any]] = []
    alias_records: List[Dict[str, Any]] = []

    for pageid, rec in sorted(canonical_by_pageid.items(), key=lambda kv: int(kv[1]["rank"])):
        aliases = aliases_by_pageid[pageid]
        pub_date = str(rec.get("revision_timestamp", "2026-01-01"))[:10]
        entry = {
            "id": rec["doc_id"],
            "title": rec["resolved_title"],
            "text": rec["text"],
            "published_date": pub_date,
            "source": f"Wikipedia: {rec['resolved_title']}",
            "aliases": aliases,
            "pageid": pageid,
            "revid": int(rec["revid"]),
        }
        corpus_docs.append(entry)
        if len(aliases) > 1 or rec.get("redirected_from"):
            alias_records.append({
                "canonical_id": rec["doc_id"],
                "pageid": pageid,
                "revid": int(rec["revid"]),
                "resolved_title": rec["resolved_title"],
                "redirected_from": rec.get("redirected_from"),
                "aliases": aliases,
            })

    with open(corpus_path, "w", encoding="utf-8") as f:
        for doc in corpus_docs:
            f.write(json.dumps(doc, ensure_ascii=False) + "\n")

    corpus_sha = compute_file_sha256(corpus_path)

    corpus_manifest = {
        "profile_name": output_dir.name,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "source_snapshot": str(snapshot_dir).replace("\\", "/"),
        "snapshot_aggregate_sha256": snap_articles_sha,
        "corpus_sha256": corpus_sha,
        "selection_seed": snap_manifest.get("selection", {}).get("seed"),
        "counts": {
            "snapshot_selected": snap_manifest.get("counts", {}).get("selected"),
            "snapshot_fetched": len(raw_records),
            "excluded_unavailable": len(unavailable),
            "excluded_disambiguation": len(excluded_disambiguation),
            "deduplicated_duplicates": len(deduplicated_duplicates),
            "final_documents": len(corpus_docs),
        },
        "exclusions": {
            "unavailable": unavailable,
            "disambiguation": excluded_disambiguation,
            "deduplicated_duplicates": deduplicated_duplicates,
        },
        "alias_mappings": alias_records,
        "limitations": {
            "revision_drift": (
                "Corpus documents reflect December 2026 Wikimedia API revisions rather than the "
                "2017 FEVER Wikipedia dump. Some 2017 entities were renamed, redirected, or converted "
                "into disambiguation pages (excluded)."
            ),
            "test_independence": "Built strictly from dev_pool snapshot without inspecting test claims or annotations.",
        },
        "licensing": snap_manifest.get("licensing"),
    }
    manifest_out = output_dir / "corpus_manifest.json"
    manifest_out.write_text(json.dumps(corpus_manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    logger.info(
        f"Built expanded corpus: {len(corpus_docs)} documents at {corpus_path} (SHA-256: {corpus_sha})"
    )
    return corpus_manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Build expanded corpus from frozen Wikipedia snapshot")
    parser.add_argument(
        "--snapshot_dir",
        type=str,
        default="data/raw/wiki_snapshots/fever_devpool_1000_seed42",
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default="data/expanded/fever_devpool_1000_seed42",
    )
    args = parser.parse_args()
    manifest = build_expanded_corpus(Path(args.snapshot_dir), Path(args.output_dir))
    print(json.dumps(manifest["counts"], indent=2))
    print(f"corpus_sha256={manifest['corpus_sha256']}")


if __name__ == "__main__":
    main()
