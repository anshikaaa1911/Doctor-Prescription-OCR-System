"""Deterministic MedDoc orchestration for the existing prescription pipeline."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from src.drug_normalizer import normalize_medicines
from src.evidence_store import retrieve_local_evidence
from src.meddoc_contracts import MedDocResult, UncertaintyAssessment
from src.safety_rules import evaluate_safety_rules


logger = logging.getLogger(__name__)


def orchestrate_meddoc(extracted_fields: dict) -> MedDocResult:
    """Run normalization, evidence lookup, deterministic rules, and review routing."""

    medicines = normalize_medicines(extracted_fields.get("medicines", []))
    findings = evaluate_safety_rules(medicines)

    evidence = []
    for medicine in medicines:
        evidence.extend(retrieve_local_evidence(medicine.canonical_name or medicine.raw_name))

    evidence = list({record.source_id: record for record in evidence}.values())
    confidences = extracted_fields.get("confidences", {})
    medicine_confidence = float(confidences.get("medicines", 0.0) or 0.0)
    normalized_count = sum(1 for medicine in medicines if medicine.normalization_confidence >= 0.5)
    normalization_ratio = normalized_count / len(medicines) if medicines else 0.0
    uncertainty_score = max(
        0.0,
        min(
            1.0,
            (1.0 - medicine_confidence) * 0.45
            + (1.0 - normalization_ratio) * 0.35
            + (0.25 if not medicines else 0.0),
        ),
    )

    reasons: list[str] = []
    if not medicines:
        reasons.append("No medicine entities were extracted.")
    if medicine_confidence < 0.7:
        reasons.append("Medicine extraction confidence is below the review threshold.")
    if normalization_ratio < 1.0:
        reasons.append("One or more medicine names could not be normalized.")
    if any(finding.severity == "critical" for finding in findings):
        reasons.append("A critical deterministic rule requires review.")

    insufficient = uncertainty_score >= 0.5 or bool(reasons)
    status = "human_review_required" if insufficient else "sufficient_evidence"

    logger.info(
        "MedDoc orchestration status=%s uncertainty=%.3f medicines=%d findings=%d",
        status,
        uncertainty_score,
        len(medicines),
        len(findings),
    )

    return MedDocResult(
        status=status,
        normalized_medicines=medicines,
        findings=findings,
        evidence=evidence,
        uncertainty=UncertaintyAssessment(
            score=round(uncertainty_score, 3),
            insufficient_evidence=insufficient,
            reasons=reasons,
        ),
        audit={
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "policy_version": "meddoc-deterministic-v1",
        },
    )
