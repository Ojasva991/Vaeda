"""
Hindi (Devanagari) and Hinglish (Hindi in Latin letters) matching for the
red-flag rule engine.

Why not just more substring keywords: Hinglish has no standard spelling
("seene", "sine", "seena"; "takleef", "taklif"), and words come in free
order ("seene mein bahut tez dard"). So instead of fixed phrases we match
CONCEPTS: a rule fires when words from each of its groups appear close
together (within `window` words), in any order.

Everything here is deterministic and auditable - plain word lists, no AI.
Same safety stance as app/rules/engine.py: over-escalating is the safe
failure direction, so rules are deliberately broad.

IMPORTANT: the word lists in red_flags.py were drafted by an AI assistant
and have NOT yet been reviewed by a native Hindi speaker and a doctor.
Treat them as a first version to be measured (Phase 5/6 evaluation set).
"""

import itertools
import re
import unicodedata
from dataclasses import dataclass

# Letters/digits of Latin script and Devanagari (excluding the danda marks).
_TOKEN = re.compile(r"[a-z0-9\u0900-\u0963\u0966-\u097F]+")


def _canon_roman(token: str) -> str:
    """Collapse the usual spelling wobble of romanised Hindi."""
    token = re.sub(r"(.)\1+", r"\1", token)  # baaahut, dardd, sooo
    token = token.replace("ph", "f").replace("au", "o")
    return (
        token.replace("z", "j").replace("w", "v").replace("e", "i").replace("o", "u")
    )


def _canon_devanagari(token: str) -> str:
    # chandrabindu -> anusvara (saans spelled both ways), drop nukta (zeher/jeher)
    return token.replace("\u0901", "\u0902").replace("\u093c", "")


def canonical(token: str) -> str:
    return _canon_roman(token) if token.isascii() else _canon_devanagari(token)


def tokenize(text: str) -> list[str]:
    text = unicodedata.normalize("NFC", text).lower()
    text = text.replace("\u200d", "").replace("\u200c", "")
    return [canonical(t) for t in _TOKEN.findall(text)]


@dataclass(frozen=True)
class ConceptRule:
    name: str  # shown to the person as the reason, e.g. "chest pain (Hindi/Hinglish)"
    groups: tuple[frozenset, ...]  # canonicalised words; ALL groups must be present
    window: int  # max distance, in words, between the earliest and latest match


def rule(name: str, *groups: list[str] | tuple[str, ...] | set[str], window: int = 4) -> ConceptRule:
    return ConceptRule(
        name=name,
        groups=tuple(frozenset(canonical(w) for w in g) for g in groups),
        window=window,
    )


def _rule_matches(tokens: list[str], r: ConceptRule) -> bool:
    positions = [[i for i, t in enumerate(tokens) if t in group] for group in r.groups]
    if any(not p for p in positions):
        return False
    for combo in itertools.product(*positions):
        if len(set(combo)) == len(combo) and max(combo) - min(combo) <= r.window:
            return True
    return False


def find_matches(text: str, rules: list[ConceptRule] | tuple[ConceptRule, ...]) -> list[str]:
    """Names of every rule that matches `text` (empty list if none)."""
    tokens = tokenize(text)
    if not tokens:
        return []
    return [r.name for r in rules if _rule_matches(tokens, r)]
