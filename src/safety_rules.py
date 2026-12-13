"""Deterministic prescription quality and safety rules.

These rules are conservative quality checks, not a diagnosis or prescribing recommendation.
"""

from __future__ import annotations

import re

from src.meddoc_contracts import NormalizedMedicine, SafetyFinding


DOSAGE_PATTERN = re.compile(
    r"(?P<amount>\d+(?:\.\d+)?)\s*(?P<unit>mg|mcg|g|ml|iu|units?|%)",
    re.IGNORECASE,
)


def evaluate_safety_rules(medicines: list[NormalizedMedicine]) -> list[SafetyFinding]:
    """Run deterministic completeness, format, and ambiguity checks."""

    findings: list[SafetyFinding] = []
    canonical_counts: dict[str, int] = {}

    for medicine in medicines:
        label = medicine.canonical_name or medicine.raw_name

        if medicine.normalization_confidence < 0.5:
            findings.append(
                SafetyFinding(
                    code="MED_UNKNOWN",
                    severity="warning",
                    message="Medicine name could not be normalized; verify against a drug reference.",
                    medicine=label,
                )
            )

        if medicine.dosage:
            match = DOSAGE_PATTERN.fullmatch(medicine.dosage.strip())
            if not match:
                findings.append(
                    SafetyFinding(
                        code="DOSAGE_FORMAT_AMBIGUOUS",
                        severity="warning",
                        message="Dosage does not match a supported amount-and-unit format.",
                        medicine=label,
                    )
                )
            elif float(match.group("amount")) <= 0:
                findings.append(
                    SafetyFinding(
                        code="DOSAGE_NONPOSITIVE",
                        severity="critical",
                        message="Dosage amount must be greater than zero.",
                        medicine=label,
                    )
                )
        else:
            findings.append(
                SafetyFinding(
                    code="DOSAGE_MISSING",
                    severity="warning",
                    message="Dosage is missing and requires human verification.",
                    medicine=label,
                )
            )

        if not medicine.frequency:
            findings.append(
                SafetyFinding(
                    code="FREQUENCY_MISSING",
                    severity="warning",
                    message="Frequency is missing and requires human verification.",
                    medicine=label,
                )
            )

        canonical = medicine.canonical_name or medicine.raw_name.lower()
        canonical_counts[canonical] = canonical_counts.get(canonical, 0) + 1

    for name, count in canonical_counts.items():
        if count > 1:
            findings.append(
                SafetyFinding(
                    code="DUPLICATE_MEDICINE",
                    severity="warning",
                    message="The same medicine appears more than once; review for duplication or separate instructions.",
                    medicine=name,
                )
            )

    return findings
