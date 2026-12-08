"""Claim processing and atomic proposition decomposition."""

from abc import ABC, abstractmethod
import re
from typing import List, Optional
from src.pipeline.schema import SubClaim

_SUBJECT_PRONOUNS = {"he", "she", "it", "they"}
_TRAILING_NON_CLAUSE_WORDS = {
    "both", "neither", "either", "between", "from", "of", "in", "on", "at",
    "by", "for", "with", "to", "a", "an", "the", "and", "or", "nor",
}
_AUX_OR_COPULA = {
    "is", "are", "was", "were", "be", "been", "being",
    "has", "have", "had", "do", "does", "did",
    "can", "could", "will", "would", "shall", "should", "may", "might", "must",
}
_CONNECTORS = {
    "of", "the", "a", "an", "in", "on", "at", "by", "for", "with", "to", "from", "and", "or", "nor",
}


def _has_predicate(clause: str) -> bool:
    """Heuristic check that a clause contains a verb/predicate and is not a bare entity phrase."""
    tokens = [re.sub(r"^[^\w]+|[^\w]+$", "", t) for t in clause.split()]
    tokens = [t for t in tokens if t]
    if len(tokens) < 3:
        return False

    lower_tokens = [t.lower() for t in tokens]
    if lower_tokens[-1] in _TRAILING_NON_CLAUSE_WORDS:
        return False

    if any(t in _AUX_OR_COPULA for t in lower_tokens):
        return True

    # Require at least one lowercase content word (typically a verb/predicate)
    return any(t.islower() and len(t) >= 2 and t not in _CONNECTORS for t in tokens)


def _extract_subject(first_part: str) -> Optional[str]:
    """Extract the leading subject phrase from a declarative first clause."""
    tokens = first_part.split()
    if len(tokens) < 2:
        return None

    subj_tokens: List[str] = []
    starts_with_det = tokens[0].lower() in {"the", "a", "an", "this", "that", "these", "those"}
    for idx, tok in enumerate(tokens):
        clean = re.sub(r"^[^\w]+|[^\w]+$", "", tok)
        low = clean.lower()
        if idx > 0:
            if idx == 1 and starts_with_det:
                subj_tokens.append(tok)
                continue
            if low in _AUX_OR_COPULA or (clean.islower() and low not in _CONNECTORS):
                break
        subj_tokens.append(tok)
        if len(subj_tokens) >= 4:
            break

    if not subj_tokens or len(subj_tokens) == len(tokens):
        return None
    return " ".join(subj_tokens)


class BaseClaimDecomposer(ABC):
    """Abstract interface for claim decomposition."""

    @abstractmethod
    def decompose(self, claim: str) -> List[SubClaim]:
        """Decompose a textual claim into atomic subclaims."""
        pass


class RuleBasedClaimDecomposer(BaseClaimDecomposer):
    """Deterministic rule-based claim decomposer.

    Splits compound propositions on semicolons and coordinating conjunctions only
    when both sides form valid predicate-bearing clauses, resolving leading
    pronouns and carrying forward the subject for coordinated predicates.
    """

    def __init__(self, min_tokens_for_split: int = 6):
        self.min_tokens_for_split = min_tokens_for_split

    def _resolve_second_clause(self, first_part: str, second_part: str) -> Optional[str]:
        """Ensure second clause has an explicit subject and valid predicate."""
        second_tokens = second_part.split()
        if not second_tokens:
            return None

        first_word_clean = re.sub(r"^[^\w]+|[^\w]+$", "", second_tokens[0]).lower()
        subject = _extract_subject(first_part)

        # Case 1: Leading third-person subject pronoun -> resolve to extracted subject
        if first_word_clean in _SUBJECT_PRONOUNS:
            if not subject:
                return None
            remainder = " ".join(second_tokens[1:]).strip()
            resolved = f"{subject} {remainder}".strip()
            return resolved if _has_predicate(resolved) else None

        # Case 2: Coordinated verb phrase starting with lowercase verb -> carry forward subject
        if second_tokens[0].islower() and first_word_clean not in _CONNECTORS:
            # Avoid treating short noun phrases (e.g., "both cable and satellite television") as verb phrases
            if len(second_tokens) < 3:
                return None
            first_low = first_word_clean
            looks_like_verb = (
                first_low in _AUX_OR_COPULA
                or first_low.endswith(("ed", "ing", "es", "s"))
                or len(second_tokens) >= 4
            )
            if not looks_like_verb or not subject:
                return None
            resolved = f"{subject} {second_part}".strip()
            return resolved if _has_predicate(resolved) else None

        # Case 3: Independent second clause with its own subject & predicate
        return second_part if _has_predicate(second_part) else None

    def decompose(self, claim: str) -> List[SubClaim]:
        text = claim.strip()
        tokens = text.split()
        if len(tokens) < self.min_tokens_for_split:
            return [SubClaim(id="subclaim_1", text=text)]

        parts: List[str] = []

        # Split on semicolon first if present
        if ";" in text:
            raw_parts = [p.strip() for p in text.split(";") if p.strip()]
            if len(raw_parts) == 2 and _has_predicate(raw_parts[0]):
                resolved_second = self._resolve_second_clause(raw_parts[0], raw_parts[1])
                if resolved_second:
                    parts = [raw_parts[0], resolved_second]

        if not parts:
            pattern = re.compile(r"^(.*?)(?:,\s*|\s+)(?:and|but|while)\s+(.*)$", re.IGNORECASE)
            match = pattern.match(text)
            if match:
                first_part = match.group(1).strip()
                second_part = match.group(2).strip()
                first_tail_words = {
                    re.sub(r"^[^\w]+|[^\w]+$", "", w).lower() for w in first_part.split()[-3:]
                }
                if not (first_tail_words & {"both", "neither", "either", "between"}) and _has_predicate(first_part):
                    resolved_second = self._resolve_second_clause(first_part, second_part)
                    if resolved_second:
                        parts = [first_part, resolved_second]

        if not parts:
            return [SubClaim(id="subclaim_1", text=text)]

        subclaims: List[SubClaim] = []
        for idx, part in enumerate(parts, 1):
            cleaned = part.strip().rstrip(".")
            if cleaned:
                subclaims.append(SubClaim(id=f"subclaim_{idx}", text=f"{cleaned}."))

        return subclaims or [SubClaim(id="subclaim_1", text=text)]
