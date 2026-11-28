"""
Deterministic drug-name resolution and pairwise interaction lookup
against app/interactions/corpus.py's curated list, plus the local
medicine list in app/interactions/medicines.py (Indian brand names and
combination tablets).

No fuzzy matching, no AI-assisted name resolution - a name either
matches a known alias (case-insensitively, trimmed) or it doesn't.
This is a deliberate choice: guessing at drug identity in a
safety-relevant feature is exactly the kind of "helpful" that becomes
dangerous when it guesses wrong. An unmatched name is reported back to
the caller explicitly instead.

How brands reach the interaction table: "Ecosprin" is found in
medicines.py -> generic "Aspirin" -> corpus.py knows "aspirin". A
combination such as "Combiflam" expands into its components (ibuprofen,
paracetamol) so an interaction with any component is still flagged.
"""

from dataclasses import dataclass

from app.interactions.corpus import INTERACTIONS, DrugEntry, InteractionEntry
from app.interactions.medicines import MedicineInfo, find_medicine


@dataclass(frozen=True)
class ResolvedDrug:
    input_name: str
    canonical_name: str


@dataclass(frozen=True)
class InteractionMatch:
    drug_a: str  # the two INPUT names (as the person typed them) that matched
    drug_b: str
    severity: str
    description: str


@dataclass(frozen=True)
class AnalyzedDrug:
    input_name: str
    medicine: MedicineInfo | None  # from the local list, if known there
    keys: frozenset  # canonical names in corpus.py this input maps to (may be empty)
    recognized: bool  # known in the local list OR in the interaction table


@dataclass(frozen=True)
class Analysis:
    drugs: tuple[AnalyzedDrug, ...]
    matches: tuple[InteractionMatch, ...]


def _build_alias_index() -> dict[str, DrugEntry]:
    """Maps every lowercased alias/canonical name to its DrugEntry."""
    index: dict[str, DrugEntry] = {}
    for entry in INTERACTIONS:
        for drug in (entry.drug_a, entry.drug_b):
            for name in drug.all_names():
                index[name.lower()] = drug
    return index


_ALIAS_INDEX = _build_alias_index()


def _build_pair_index() -> dict[frozenset, InteractionEntry]:
    """Maps a frozenset of the two canonical drug names to their entry."""
    index: dict[frozenset, InteractionEntry] = {}
    for entry in INTERACTIONS:
        key = frozenset({entry.drug_a.canonical_name, entry.drug_b.canonical_name})
        index[key] = entry
    return index


_PAIR_INDEX = _build_pair_index()


def resolve_drug_name(name: str) -> ResolvedDrug | None:
    """Returns the canonical drug this name matches in the interaction table, or None."""
    normalized = name.strip().lower()
    drug = _ALIAS_INDEX.get(normalized)
    if drug is None:
        return None
    return ResolvedDrug(input_name=name, canonical_name=drug.canonical_name)


def _interaction_keys(name: str, medicine: MedicineInfo | None) -> frozenset:
    keys: set[str] = set()
    direct = _ALIAS_INDEX.get(name.strip().lower())
    if direct is not None:
        keys.add(direct.canonical_name)
    if medicine is not None:
        candidates = [medicine.generic_name.lower(), *medicine.components]
        if medicine.interaction_group:
            candidates.append(medicine.interaction_group)
        for candidate in candidates:
            drug = _ALIAS_INDEX.get(candidate)
            if drug is not None:
                keys.add(drug.canonical_name)
    return frozenset(keys)


def analyze(drug_names: list[str]) -> Analysis:
    """
    Resolves every name (interaction table first, then the local medicine
    list) and checks each pair of inputs against the interaction table.
    Works for a single name too (then there are simply no pairs).
    """
    drugs: list[AnalyzedDrug] = []
    for name in drug_names:
        medicine = find_medicine(name)
        keys = _interaction_keys(name, medicine)
        drugs.append(
            AnalyzedDrug(
                input_name=name,
                medicine=medicine,
                keys=keys,
                recognized=bool(keys) or medicine is not None,
            )
        )

    matches: list[InteractionMatch] = []
    seen_pairs: set[frozenset] = set()
    for i in range(len(drugs)):
        for j in range(i + 1, len(drugs)):
            for a in drugs[i].keys:
                for b in drugs[j].keys:
                    if a == b:
                        continue  # e.g. "advil" and "ibuprofen" - same drug listed twice
                    pair_key = frozenset({a, b})
                    if pair_key in seen_pairs:
                        continue
                    entry = _PAIR_INDEX.get(pair_key)
                    if entry is None:
                        continue
                    seen_pairs.add(pair_key)
                    matches.append(
                        InteractionMatch(
                            drug_a=drugs[i].input_name,
                            drug_b=drugs[j].input_name,
                            severity=entry.severity.value,
                            description=entry.description,
                        )
                    )
    return Analysis(drugs=tuple(drugs), matches=tuple(matches))


def check_interactions(drug_names: list[str]) -> tuple[list[InteractionMatch], list[str]]:
    """
    Backwards-compatible wrapper: returns (matches, unrecognized_names).
    unrecognized_names is never silently dropped - "we didn't check this
    one" is materially different from "we checked it and found nothing".
    """
    analysis = analyze(drug_names)
    unrecognized = [d.input_name for d in analysis.drugs if not d.recognized]
    return list(analysis.matches), unrecognized
