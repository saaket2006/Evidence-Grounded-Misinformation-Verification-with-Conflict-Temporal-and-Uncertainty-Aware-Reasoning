"""Acquire an immutable, provenance-tracked Wikipedia snapshot via Wikimedia API.

Selects up to N unique Wikipedia titles strictly from the FEVER dev_pool
(never inspecting test_pool or test.jsonl), fetches full-article plain-text
extracts (without exintro=1) alongside pageid, revid, revision timestamp,
and canonical URL, and stores an immutable snapshot with per-article and
aggregate SHA-256 integrity hashes.
"""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
import logging
from pathlib import Path
import random
import re
import sys
import threading
import time
from typing import Any, Dict, List, Optional, Tuple
import urllib.parse

import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

WIKIMEDIA_API_URL = "https://en.wikipedia.org/w/api.php"
USER_AGENT = "MisinfoVerificationResearch/1.0 (academic-research; evidence-grounded-verification)"
WIKIPEDIA_LICENSE = "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/) and GFDL"
FEVER_LICENSE = "FEVER annotations: CC BY-SA 3.0 (https://fever.ai/)"


def decode_fever_title(title: str) -> str:
    """Decode FEVER-specific escaped characters in Wikipedia titles."""
    return (
        title.replace("-LRB-", "(")
        .replace("-RRB-", ")")
        .replace("-COLON-", ":")
        .replace("-SLASH-", "/")
        .replace("_", " ")
        .strip()
    )


def slugify_title(title: str) -> str:
    """Generate safe document ID slug matching scripts/prepare_data.py."""
    clean = re.sub(r"[^\w\s-]", "", title.lower())
    return re.sub(r"[\s-]+", "_", clean).strip("_")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def select_devpool_titles(
    raw_file: Path,
    target_size: int = 1000,
    seed: int = 42,
) -> Tuple[List[Dict[str, Any]], int]:
    """Deterministically select top-K Wikipedia titles strictly from dev_pool."""
    if not raw_file.exists():
        raise FileNotFoundError(f"Raw FEVER file not found: {raw_file}")

    with open(raw_file, "r", encoding="utf-8") as f:
        all_claims = [json.loads(line) for line in f if line.strip()]

    random.seed(seed)
    shuffled = list(all_claims)
    random.shuffle(shuffled)

    dev_pool = shuffled[: len(all_claims) // 2]

    dev_title_freq: Counter = Counter()
    for c in dev_pool:
        if c.get("label") in ("SUPPORTS", "REFUTES"):
            for ev_group in c.get("evidence", []):
                for ev in ev_group:
                    if len(ev) >= 3 and ev[2]:
                        dev_title_freq[ev[2]] += 1

    # Deterministic tie-breaking: descending frequency, then ascending raw_title
    ranked = sorted(dev_title_freq.items(), key=lambda x: (-x[1], x[0]))[:target_size]
    selected = [
        {
            "rank": idx,
            "raw_title": raw_t,
            "decoded_title": decode_fever_title(raw_t),
            "dev_pool_frequency": int(freq),
        }
        for idx, (raw_t, freq) in enumerate(ranked, 1)
    ]
    return selected, len(dev_pool)


_THREAD_LOCAL = threading.local()


def _get_session() -> requests.Session:
    sess = getattr(_THREAD_LOCAL, "session", None)
    if sess is None:
        sess = requests.Session()
        sess.headers.update({"User-Agent": USER_AGENT})
        _THREAD_LOCAL.session = sess
    return sess


def fetch_single_article(
    item: Dict[str, Any],
    max_retries: int = 5,
    timeout: float = 20.0,
    min_delay_s: float = 0.35,
) -> Dict[str, Any]:
    """Fetch full plain-text extract + revision/url/disambiguation metadata for one title."""
    raw_title = item["raw_title"]
    query_title = item["decoded_title"]
    params = {
        "action": "query",
        "prop": "extracts|revisions|info|pageprops",
        "explaintext": "1",
        "rvprop": "ids|timestamp",
        "inprop": "url",
        "ppprop": "disambiguation",
        "redirects": "1",
        "format": "json",
        "titles": query_title,
    }
    sess = _get_session()

    last_err: Optional[str] = None
    for attempt in range(max_retries + 1):
        try:
            if min_delay_s > 0:
                time.sleep(min_delay_s)
            resp = sess.get(WIKIMEDIA_API_URL, params=params, timeout=timeout)
            if resp.status_code in (429, 500, 502, 503, 504):
                last_err = f"HTTP {resp.status_code}"
                if attempt < max_retries:
                    retry_after = resp.headers.get("Retry-After")
                    wait_s = float(retry_after) + 1.0 if (retry_after and retry_after.isdigit()) else (2.0 * (2 ** attempt))
                    time.sleep(min(wait_s, 65.0))
                    continue
                break
            resp.raise_for_status()
            data = resp.json()
            fetch_ts = datetime.now(timezone.utc).isoformat()
            query_data = data.get("query", {})
            pages = query_data.get("pages", {})
            redirects = query_data.get("redirects", [])
            redirected_from = redirects[0].get("from") if redirects else None

            if not pages:
                return {
                    "status": "unavailable",
                    "reason": "empty_pages_response",
                    **item,
                    "fetch_timestamp_utc": fetch_ts,
                }

            pid_str, page = next(iter(pages.items()))
            if "missing" in page or int(pid_str) < 0:
                return {
                    "status": "unavailable",
                    "reason": "page_missing",
                    **item,
                    "fetch_timestamp_utc": fetch_ts,
                }

            extract = (page.get("extract") or "").strip()
            if not extract:
                return {
                    "status": "unavailable",
                    "reason": "empty_extract",
                    "pageid": int(page.get("pageid", pid_str)),
                    **item,
                    "fetch_timestamp_utc": fetch_ts,
                }

            revs = page.get("revisions") or []
            rev0 = revs[0] if revs else {}
            revid = rev0.get("revid")
            rev_ts = rev0.get("timestamp")
            source_url = page.get("fullurl") or f"https://en.wikipedia.org/?curid={page.get('pageid', pid_str)}"
            resolved_title = page.get("title") or query_title
            is_disambig = "disambiguation" in (page.get("pageprops") or {})

            if revid is None or not rev_ts:
                return {
                    "status": "failed",
                    "reason": "missing_revision_metadata",
                    **item,
                    "fetch_timestamp_utc": fetch_ts,
                }

            return {
                "status": "success",
                "rank": item["rank"],
                "raw_title": raw_title,
                "decoded_title": query_title,
                "resolved_title": resolved_title,
                "doc_id": f"wiki_{slugify_title(query_title)}",
                "dev_pool_frequency": item["dev_pool_frequency"],
                "pageid": int(page["pageid"]),
                "revid": int(revid),
                "revision_timestamp": str(rev_ts),
                "source_url": str(source_url),
                "fetch_timestamp_utc": fetch_ts,
                "redirected_from": redirected_from,
                "is_disambiguation": bool(is_disambig),
                "content_sha256": sha256_text(extract),
                "text_chars": len(extract),
                "text_bytes": len(extract.encode("utf-8")),
                "license": WIKIPEDIA_LICENSE,
                "attribution": f"Wikipedia contributors, '{resolved_title}' (revision {revid}), {source_url}",
                "text": extract,
            }

        except requests.exceptions.HTTPError as e:
            last_err = f"HTTP {e.response.status_code if e.response else 'unknown'}: {e}"
            break
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
            if attempt < max_retries:
                time.sleep(1.0 * (2 ** attempt))
                continue
            break

    return {
        "status": "failed",
        "reason": last_err or "unknown_error",
        **item,
        "fetch_timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }


def validate_snapshot(snapshot_dir: Path) -> Dict[str, Any]:
    """Validate every stored article hash, metadata completeness, and aggregate hash."""
    manifest_path = snapshot_dir / "manifest.json"
    articles_path = snapshot_dir / "articles.jsonl"
    if not manifest_path.exists() or not articles_path.exists():
        raise FileNotFoundError(f"Incomplete snapshot in {snapshot_dir}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    actual_agg_hash = sha256_file(articles_path)
    if actual_agg_hash != manifest.get("aggregate_snapshot_sha256"):
        raise ValueError(
            f"Aggregate snapshot SHA-256 mismatch: expected {manifest.get('aggregate_snapshot_sha256')}, "
            f"got {actual_agg_hash}."
        )

    required_fields = (
        "raw_title", "decoded_title", "resolved_title", "doc_id", "pageid", "revid",
        "revision_timestamp", "source_url", "fetch_timestamp_utc", "content_sha256",
        "license", "attribution", "text",
    )
    verified_count = 0
    total_chars = 0
    total_text_bytes = 0

    with open(articles_path, "r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            rec = json.loads(line)
            for field in required_fields:
                if field not in rec or rec[field] in (None, ""):
                    raise ValueError(f"Line {line_no}: missing required metadata field '{field}'.")
            computed_hash = sha256_text(rec["text"])
            if computed_hash != rec["content_sha256"]:
                raise ValueError(f"Line {line_no} ({rec['raw_title']}): content SHA-256 mismatch.")
            verified_count += 1
            total_chars += len(rec["text"])
            total_text_bytes += len(rec["text"].encode("utf-8"))

    if verified_count != manifest.get("counts", {}).get("fetched"):
        raise ValueError(
            f"Article count mismatch: manifest says {manifest.get('counts', {}).get('fetched')}, "
            f"found {verified_count}."
        )

    return {
        "validated_articles": verified_count,
        "aggregate_snapshot_sha256": actual_agg_hash,
        "total_text_chars": total_chars,
        "total_text_bytes": total_text_bytes,
    }


def run_acquisition(
    raw_file: Path,
    snapshot_dir: Path,
    target_size: int = 1000,
    seed: int = 42,
    max_workers: int = 4,
) -> Dict[str, Any]:
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    selected, dev_pool_size = select_devpool_titles(raw_file, target_size=target_size, seed=seed)
    (snapshot_dir / "selected_titles.json").write_text(
        json.dumps(selected, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    checkpoint_path = snapshot_dir / "checkpoint.jsonl"
    completed_by_raw: Dict[str, Dict[str, Any]] = {}
    if checkpoint_path.exists():
        with open(checkpoint_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    # Retry previously failed entries on resume; keep success & unavailable
                    if rec.get("status") in ("success", "unavailable"):
                        completed_by_raw[rec["raw_title"]] = rec
        logger.info(f"Resumed from checkpoint: {len(completed_by_raw)} titles already resolved.")

    pending = [item for item in selected if item["raw_title"] not in completed_by_raw]
    logger.info(
        f"Acquiring {len(pending)}/{len(selected)} Wikipedia articles "
        f"(full-article extracts, exlimit=1, workers={max_workers})..."
    )

    write_lock = threading.Lock()
    done_counter = 0
    with open(checkpoint_path, "a", encoding="utf-8") as ckpt_file:
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = {pool.submit(fetch_single_article, item): item for item in pending}
            for fut in as_completed(futures):
                res = fut.result()
                with write_lock:
                    ckpt_file.write(json.dumps(res, ensure_ascii=False) + "\n")
                    ckpt_file.flush()
                    completed_by_raw[res["raw_title"]] = res
                    done_counter += 1
                    if done_counter % 100 == 0 or done_counter == len(pending):
                        logger.info(f"Progress: {done_counter}/{len(pending)} pending titles processed.")

    # Emit deterministic ordered outputs matching selected_titles rank
    ordered_results = [completed_by_raw[item["raw_title"]] for item in selected]
    successes = [r for r in ordered_results if r["status"] == "success"]
    unavailable = [r for r in ordered_results if r["status"] == "unavailable"]
    failed = [r for r in ordered_results if r["status"] == "failed"]
    redirected = [
        {
            "raw_title": r["raw_title"],
            "decoded_title": r["decoded_title"],
            "redirected_from": r["redirected_from"],
            "resolved_title": r["resolved_title"],
            "pageid": r["pageid"],
            "revid": r["revid"],
        }
        for r in successes
        if r.get("redirected_from")
    ]
    disambiguations = [
        {
            "raw_title": r["raw_title"],
            "resolved_title": r["resolved_title"],
            "pageid": r["pageid"],
            "revid": r["revid"],
        }
        for r in successes
        if r.get("is_disambiguation")
    ]

    articles_path = snapshot_dir / "articles.jsonl"
    with open(articles_path, "w", encoding="utf-8") as f:
        for r in successes:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    (snapshot_dir / "successful_titles.json").write_text(
        json.dumps(
            [
                {
                    "rank": r["rank"],
                    "raw_title": r["raw_title"],
                    "doc_id": r["doc_id"],
                    "pageid": r["pageid"],
                    "revid": r["revid"],
                    "revision_timestamp": r["revision_timestamp"],
                    "content_sha256": r["content_sha256"],
                    "text_chars": r["text_chars"],
                }
                for r in successes
            ],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    (snapshot_dir / "unavailable_titles.json").write_text(
        json.dumps(unavailable, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (snapshot_dir / "failed_titles.json").write_text(
        json.dumps(failed, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (snapshot_dir / "redirected_titles.json").write_text(
        json.dumps(redirected, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (snapshot_dir / "disambiguation_titles.json").write_text(
        json.dumps(disambiguations, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    agg_hash = sha256_file(articles_path)
    total_text_bytes = sum(r["text_bytes"] for r in successes)
    total_text_chars = sum(r["text_chars"] for r in successes)
    total_snapshot_bytes = sum(p.stat().st_size for p in snapshot_dir.iterdir() if p.is_file())

    manifest = {
        "snapshot_name": snapshot_dir.name,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "selection": {
            "source_file": str(raw_file).replace("\\", "/"),
            "pool": "dev_pool_only (first 50% of shuffled fever_paper_dev.jsonl)",
            "dev_pool_claims": dev_pool_size,
            "seed": seed,
            "ranking_rule": "descending dev_pool frequency, ascending raw_title",
            "target_titles": target_size,
            "test_data_accessed": False,
        },
        "wikimedia_api": {
            "endpoint": WIKIMEDIA_API_URL,
            "parameters": "action=query&prop=extracts|revisions|info|pageprops&explaintext=1&rvprop=ids|timestamp&inprop=url&ppprop=disambiguation&redirects=1",
            "full_article_extracts": True,
            "exintro": False,
        },
        "licensing": {
            "wikipedia_text": WIKIPEDIA_LICENSE,
            "fever_annotations": FEVER_LICENSE,
        },
        "counts": {
            "selected": len(selected),
            "fetched": len(successes),
            "redirected": len(redirected),
            "disambiguation": len(disambiguations),
            "unavailable": len(unavailable),
            "failed": len(failed),
        },
        "storage": {
            "articles_jsonl_bytes": articles_path.stat().st_size,
            "total_text_chars": total_text_chars,
            "total_text_bytes": total_text_bytes,
            "total_snapshot_bytes": total_snapshot_bytes,
        },
        "aggregate_snapshot_sha256": agg_hash,
    }
    (snapshot_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    validation = validate_snapshot(snapshot_dir)
    logger.info(f"Snapshot validated: {validation}")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Acquire authorized Wikipedia snapshot from dev_pool")
    parser.add_argument("--raw_file", type=str, default="data/raw/fever_paper_dev.jsonl")
    parser.add_argument("--snapshot_dir", type=str, default="data/raw/wiki_snapshots/fever_devpool_1000_seed42")
    parser.add_argument("--target_size", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--validate_only", action="store_true")
    args = parser.parse_args()

    snap_dir = Path(args.snapshot_dir)
    if args.validate_only:
        res = validate_snapshot(snap_dir)
        print(json.dumps(res, indent=2))
        return

    manifest = run_acquisition(
        raw_file=Path(args.raw_file),
        snapshot_dir=snap_dir,
        target_size=args.target_size,
        seed=args.seed,
        max_workers=args.workers,
    )
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
