"""Pydantic contracts for MedDoc Agent stages."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class EvidenceRecord(BaseModel):
    """A source-backed evidence record."""

    source_id: str
    title: str
    excerpt: str
    url: str | None = None
    retrieved_at: str


class NormalizedMedicine(BaseModel):
    """Canonical and source-aware medicine representation."""

    raw_name: str
    canonical_name: str | None
    identifier: str | None = None
    aliases: list[str] = Field(default_factory=list)
    dosage: str | None = None
    frequency: str | None = None
    duration: str | None = None
    normalization_confidence: float = Field(ge=0.0, le=1.0)
    extraction_confidence: float = Field(ge=0.0, le=1.0)


class SafetyFinding(BaseModel):
    """A deterministic, non-diagnostic safety or quality finding."""

    code: str
    severity: Literal["info", "warning", "critical"]
    message: str
    medicine: str | None = None
    evidence_ids: list[str] = Field(default_factory=list)


class UncertaintyAssessment(BaseModel):
    """Assessment used to route results for acceptance or review."""

    score: float = Field(ge=0.0, le=1.0)
    insufficient_evidence: bool
    reasons: list[str] = Field(default_factory=list)


class MedDocResult(BaseModel):
    """Orchestrated MedDoc Agent output."""

    status: Literal["sufficient_evidence", "human_review_required"]
    normalized_medicines: list[NormalizedMedicine] = Field(default_factory=list)
    findings: list[SafetyFinding] = Field(default_factory=list)
    evidence: list[EvidenceRecord] = Field(default_factory=list)
    uncertainty: UncertaintyAssessment
    audit: dict[str, str] = Field(default_factory=dict)

