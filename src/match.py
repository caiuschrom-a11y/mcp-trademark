"""Trademark similarity scoring.

Three independent dimensions:
  - Look-alike: Levenshtein/Damerau-Levenshtein on normalized strings
  - Sound-alike: Soundex / Metaphone phonetic codes
  - Token overlap: shared salient tokens after stop-word removal

Final score = max of the three. Threshold for "alert me" defaults to 0.75 but
is per-watch configurable.

Real trademark examiners ALSO consider:
  - Class overlap (US Class + International Class). Two marks in different
    classes (e.g. food vs. electronics) almost never conflict.
  - Trade dress / channel of trade.
  - Strength of senior mark (famous → broader).
We pre-filter by class before similarity scoring.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from rapidfuzz import fuzz

_NORMALIZE_RE = re.compile(r"[^a-z0-9 ]+")
_STOPWORDS = {
    "the", "a", "an", "of", "and", "for", "in", "on", "with", "co", "inc",
    "llc", "ltd", "corp", "company", "group",
}


@dataclass
class Match:
    score: float
    look_alike: float
    sound_alike: float
    token_overlap: float
    notes: str = ""


def _normalize(s: str) -> str:
    s = s.lower().strip()
    s = _NORMALIZE_RE.sub(" ", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def _soundex(s: str) -> str:
    """Classic Soundex. 4-char code. Good-enough phonetic matching for v0."""
    s = re.sub(r"[^a-z]", "", s.lower())
    if not s:
        return ""
    code = s[0].upper()
    mapping = {
        **dict.fromkeys("bfpv", "1"),
        **dict.fromkeys("cgjkqsxz", "2"),
        **dict.fromkeys("dt", "3"),
        **dict.fromkeys("l", "4"),
        **dict.fromkeys("mn", "5"),
        **dict.fromkeys("r", "6"),
    }
    last = mapping.get(s[0], "")
    for ch in s[1:]:
        digit = mapping.get(ch, "")
        if digit and digit != last:
            code += digit
        last = digit if digit else last
    return (code + "0000")[:4]


def _tokens(s: str) -> set[str]:
    return {t for t in _normalize(s).split() if t and t not in _STOPWORDS}


def score(senior_mark: str, candidate_mark: str) -> Match:
    """Score similarity of `candidate_mark` against `senior_mark`.

    Returns scores in 0.0-1.0. Higher = more likely to conflict.
    """
    s = _normalize(senior_mark)
    c = _normalize(candidate_mark)

    # Look-alike: token-set ratio handles word reordering, partial overlap.
    look = fuzz.token_set_ratio(s, c) / 100.0

    # Sound-alike: Soundex match across each word pair, take max.
    s_codes = [_soundex(t) for t in s.split() if t]
    c_codes = [_soundex(t) for t in c.split() if t]
    sound = 1.0 if s_codes and c_codes and (set(s_codes) & set(c_codes)) else 0.0

    # Token overlap: Jaccard on salient tokens.
    s_toks = _tokens(senior_mark)
    c_toks = _tokens(candidate_mark)
    if s_toks and c_toks:
        overlap = len(s_toks & c_toks) / len(s_toks | c_toks)
    else:
        overlap = 0.0

    final = max(look, sound, overlap)

    notes = []
    if look >= 0.85:
        notes.append("strong look-alike")
    if sound >= 1.0 and len(s_codes) > 0:
        notes.append("phonetically similar")
    if overlap >= 0.5:
        notes.append("salient-token overlap")

    return Match(score=final, look_alike=look, sound_alike=sound, token_overlap=overlap, notes=", ".join(notes))


def class_overlap(watched_classes: list[str] | None, hit_classes: list[str] | None) -> bool:
    """If either is missing/empty, conservatively return True."""
    if not watched_classes or not hit_classes:
        return True
    w = {c.strip() for c in watched_classes}
    h = {c.strip() for c in hit_classes}
    return bool(w & h)
