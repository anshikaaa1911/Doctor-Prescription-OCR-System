"""Tests for MedDoc deterministic normalization and orchestration."""

from src.drug_normalizer import normalize_medicines
from src.meddoc_orchestrator import orchestrate_meddoc
from src.safety_rules import evaluate_safety_rules


def test_normalizer_maps_explicit_alias() -> None:
    medicines = normalize_medicines(
        [{"name": "Tylenol", "dosage": "500mg", "frequency": "Twice daily", "confidence": 0.9}]
    )
    assert medicines[0].canonical_name == "Paracetamol"
    assert medicines[0].normalization_confidence == 1.0


def test_safety_rules_report_missing_dosage_and_frequency() -> None:
    medicines = normalize_medicines(
        [{"name": "Amlodipine", "dosage": None, "frequency": None, "confidence": 0.8}]
    )
    findings = evaluate_safety_rules(medicines)
    codes = {finding.code for finding in findings}
    assert "DOSAGE_MISSING" in codes
    assert "FREQUENCY_MISSING" in codes


def test_orchestrator_routes_unknown_medicine_to_human_review() -> None:
    result = orchestrate_meddoc(
        {
            "medicines": [
                {
                    "name": "UnrecognizedDrug",
                    "dosage": "10mg",
                    "frequency": "Once daily",
                    "confidence": 0.6,
                }
            ],
            "confidences": {"medicines": 0.6},
        }
    )
    assert result.status == "human_review_required"
    assert result.uncertainty.insufficient_evidence is True
    assert any(finding.code == "MED_UNKNOWN" for finding in result.findings)
    assert result.evidence
