"""Small local evidence store interface for evidence-grounded safety output."""

from __future__ import annotations

from datetime import datetime, timezone

from src.meddoc_contracts import EvidenceRecord


def retrieve_local_evidence(medicine_name: str) -> list[EvidenceRecord]:
    """Return conservative, source-linked evidence records for a medicine.

    This intentionally starts with public reference information. It must not be
    presented as a complete interaction or patient-specific clinical database.
    """

    query = medicine_name.lower().strip()
    if not query:
        return []

    retrieved = datetime.now(timezone.utc).isoformat()
    return [
        EvidenceRecord(
            source_id="openfda-label-api",
            title="OpenFDA Drug Label API",
            excerpt="Public drug labeling is available for lookup and should be checked for label sections.",
            url="https://open.fda.gov/apis/drug/label/",
            retrieved_at=retrieved,
        ),
        EvidenceRecord(
            source_id="rxnorm-api",
            title="NLM RxNorm API",
            excerpt="RxNorm provides standardized drug-name concepts and terminology relationships.",
            url="https://lhncbc.nlm.nih.gov/RxNav/APIs/RxNormAPIs.html",
            retrieved_at=retrieved,
        ),
    ]
