"""Corpus management and document loading."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from src.pipeline.schema import EvidencePassage
from src.retrieval.integrity import compute_file_sha256


class CorpusManager:
    """Manages passage loading, lookup, and metadata for the evidence corpus."""

    def __init__(self, corpus_path: str | Path):
        self.corpus_path = Path(corpus_path)
        self.documents: List[Dict[str, Any]] = []
        self.doc_map: Dict[str, Dict[str, Any]] = {}
        self.alias_to_canonical: Dict[str, str] = {}
        if self.corpus_path.exists():
            self.load()

    def load(self) -> None:
        """Load corpus JSONL into memory."""
        self.documents = []
        self.doc_map = {}
        self.alias_to_canonical = {}
        with open(self.corpus_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                doc = json.loads(line)
                canonical_id = doc["id"]
                self.documents.append(doc)
                self.doc_map[canonical_id] = doc
                self.alias_to_canonical[canonical_id] = canonical_id
                for alias in doc.get("aliases") or []:
                    alias_str = str(alias).strip()
                    if alias_str and alias_str not in self.alias_to_canonical:
                        self.alias_to_canonical[alias_str] = canonical_id

    def get_alias_to_canonical(self) -> Dict[str, str]:
        """Return mapping from known document ID aliases to canonical corpus IDs."""
        return dict(self.alias_to_canonical)

    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve document by ID."""
        return self.doc_map.get(doc_id)

    def to_evidence_passage(self, doc_id: str, score: float = 0.0) -> Optional[EvidencePassage]:
        """Convert a document into a pipeline EvidencePassage object."""
        doc = self.get_document(doc_id)
        if not doc:
            return None
        return EvidencePassage(
            id=doc["id"],
            doc_id=doc["id"],
            text=doc.get("text", ""),
            source=doc.get("title", "Corpus"),
            published_date=doc.get("published_date"),
            retrieval_score=score,
            relevance_score=score,
        )

    def compute_sha256(self) -> Optional[str]:
        """Compute SHA-256 digest of the source corpus file if it exists on disk."""
        if self.corpus_path.exists():
            return compute_file_sha256(self.corpus_path)
        return None

    def __len__(self) -> int:
        return len(self.documents)
