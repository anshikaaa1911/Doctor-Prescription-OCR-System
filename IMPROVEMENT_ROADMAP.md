# Improvement Roadmap

## Phase 1: Stabilize and document

- Fix active regex defects and baseline test collection.
- Add explicit production configuration validation.
- Pin and classify Python dependencies.
- Replace test-only authentication bypass with dependency injection.
- Add strict CORS and JWT secret startup checks.
- Establish baseline extraction metrics on a manually annotated evaluation set.

## Phase 2: Evidence-aware pipeline

- Add Pydantic contracts for document, OCR, extraction, normalization, rule, and review outputs.
- Add drug entity normalization with canonical names and aliases.
- Add dosage parsing and plausibility checks.
- Add deterministic interaction rules with source provenance.
- Add a retrieval interface for local evidence records.
- Add uncertainty and insufficiency states.

## Phase 3: Agent orchestration

- Implement a real orchestrator with named stages:
  - document quality
  - OCR ensemble
  - extraction
  - normalization
  - deterministic safety rules
  - evidence retrieval
  - evidence validation
  - human review decision
- Ensure failures are stage-specific and retry-safe.
- Add request, stage, and decision audit events.

## Phase 4: Evaluation

- Annotate 50–100 prescriptions with field and medicine entities.
- Report exact match, CER, WER, entity F1, normalization accuracy, dose/risk precision/recall, ECE, Brier score, and latency.
- Compare baseline extraction against Tesseract-only and OCR ensemble variants.
- Add cross-validation and confidence calibration.
- Publish limitations and source provenance.

## Phase 5: Production hardening

- Move batch state to Redis or a managed queue.
- Move documents and results to encrypted, TTL-based storage.
- Add metrics, tracing, health dependencies, and structured logs.
- Add Docker, CI, tests, secret scanning, and deployment checks.
- Add content-type and dimensional validation.
- Add explicit human override and audit trails.

## Phase 6: Portfolio evidence

- Add a live demo, architecture diagram, benchmark report, and short technical video.
- Generate measured resume bullets only after evaluation.
- Keep unsupported clinical claims excluded from model and UI copy.

