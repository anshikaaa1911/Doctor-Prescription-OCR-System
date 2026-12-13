# Resume Project Highlights

## Status

Measured and quantified claims must not be added until the repository has a reproducible evaluation dataset and recorded benchmark results.

## Current evidence-supported description

MedDoc Agent is an evidence-aware prescription document pipeline that combines OCR, structured extraction, deterministic drug normalization, source-linked evidence retrieval, safety quality checks, uncertainty-based human-review routing, and FastAPI/React interfaces.

## ATS-friendly draft

Built a full-stack prescription document understanding system with FastAPI and React, combining OpenCV preprocessing, Tesseract/EasyOCR, structured field extraction, medicine validation, and an uncertainty-aware human-review workflow.

## Achievement bullets to verify before publishing

Replace placeholders only with measured results:

- Reduced [field/entity] extraction error from [baseline] to [result] on an annotated [N]-prescription evaluation set.
- Improved [retrieval or normalization] performance from [baseline] to [result] using [method].
- Reduced unsupported safety findings by [percentage] through deterministic evidence and review-routing policies.
- Reduced p50/p95 end-to-end processing latency from [baseline] to [result] by [optimization].
- Added [N] focused tests covering OCR preprocessing, extraction, authentication, and MedDoc routing.

## Technical interview explanation

The system preserves a deterministic baseline and adds a staged MedDoc orchestration layer. It normalizes medicine entities, retrieves public reference evidence, runs auditable quality rules, computes a conservative uncertainty score, and routes insufficient evidence to human review. It does not treat model confidence or OpenFDA name lookup as a clinical diagnosis.
