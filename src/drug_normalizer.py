"""Deterministic drug-name normalization."""

from __future__ import annotations

import re

from src.meddoc_contracts import NormalizedMedicine


DRUG_ALIASES: dict[str, tuple[str, tuple[str, ...]]] = {
    "paracetamol": ("Paracetamol", ("acetaminophen", "tylenol")),
    "acetaminophen": ("Paracetamol", ("paracetamol",)),
    "amoxicillin": ("Amoxicillin", ("amox",)),
    "amlodipine": ("Amlodipine", ("norvasc",)),
    "metformin": ("Metformin", ("glucophage",)),
    "pantoprazole": ("Pantoprazole", ("protonix",)),
    "domperidone": ("Domperidone", ("motilium",)),
    "atorvastatin": ("Atorvastatin", ("lipitor",)),
    "ibuprofen": ("Ibuprofen", ("advil", "motrin")),
    "fluoxetine": ("Fluoxetine", ("prozac",)),
    "diazepam": ("Diazepam", ("valium",)),
    "melatonin": ("Melatonin", ()),
    "multivitamin": ("Multivitamin", ("vitamin",)),
}


def normalize_name(raw_name: str) -> tuple[str | None, list[str], float]:
    """Normalize a drug name using an explicit, auditable alias table."""

    key = re.sub(r"[^a-z0-9]+", "", raw_name.lower())
    compact_aliases: dict[str, tuple[str, tuple[str, ...]]] = {}
    for canonical_key, (canonical, aliases) in DRUG_ALIASES.items():
        compact_aliases[re.sub(r"[^a-z0-9]+", "", canonical_key)] = (canonical, aliases)
        for alias in aliases:
            compact_aliases[re.sub(r"[^a-z0-9]+", "", alias)] = (canonical, aliases)

    match = compact_aliases.get(key)
    if match:
        canonical, aliases = match
        return canonical, [canonical, *aliases], 1.0
    return None, [], 0.0


def normalize_medicines(medicines: list[dict]) -> list[NormalizedMedicine]:
    """Convert extracted medicine dictionaries into normalized entities."""

    normalized: list[NormalizedMedicine] = []
    for medicine in medicines:
        raw_name = str(medicine.get("name") or "").strip()
        if not raw_name:
            continue
        canonical, aliases, score = normalize_name(raw_name)
        normalized.append(
            NormalizedMedicine(
                raw_name=raw_name,
                canonical_name=canonical,
                aliases=aliases,
                dosage=medicine.get("dosage"),
                frequency=medicine.get("frequency"),
                duration=medicine.get("duration"),
                normalization_confidence=score,
                extraction_confidence=float(medicine.get("confidence") or 0.0),
            )
        )
    return normalized
