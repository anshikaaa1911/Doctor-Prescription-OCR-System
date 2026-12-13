# Project Audit

## Scope

This audit covers the local repository implementing the Doctor Prescription OCR System and the repository snapshot used for the MedDoc Agent transformation.

## Working Components

- **FastAPI API:** health, authenticated OCR, synchronous batch OCR, background batch jobs, and history endpoints.
- **Document decoding:** JPG/PNG/EXIF handling and first-page PDF conversion.
- **Preprocessing:** resizing, grayscale conversion, CLAHE, denoising, deskewing, adaptive thresholding, morphology, and metadata.
- **OCR:** Tesseract primary engine and EasyOCR fallback with word-box output.
- **Extraction:** regex and spaCy-assisted parsing for patient, doctor, date, diagnosis, notes, medicines, dosage, frequency, and duration.
- **Validation:** OpenFDA lookup, in-process/local fuzzy matching, disk caching, and suggested corrections.
- **Authentication:** JWT bearer authentication, bcrypt password hashing, user registration/login, and MongoDB persistence.
- **Frontend:** React/Vite review workspace with upload, OCR dashboard, sandbox controls, batch queue, tables, charts, and exports.
- **Tests:** pytest coverage for extraction, preprocessing, API behavior, and authentication.

## Findings

### Bugs and correctness risks

1. `src/extractor.py` defines `PATIENT_PATTERNS` and `AGE_PATTERN` with named groups named `?P<value>`, but Python requires `(?P<value>...)`. These patterns are likely syntax or runtime regex defects.
2. The auth test bypass is environment-dependent and should not rely on checking `pytest` in `sys.modules`.
3. CORS allows every origin with credentials, which is unsafe for an authenticated deployment.
4. JWT signing falls back to a hard-coded secret; this must fail closed in production.
5. Upload filename/extension checks are based on names and do not validate MIME content or archive/binary structure.
6. OCR and preprocessing can raise low-level exceptions that are converted to generic HTTP 500 responses.
7. Batch background state is stored in process memory and is lost on restart or across multiple workers.
8. MongoDB result persistence is attempted for authenticated requests but does not enforce retention or explicit consent.
9. Some confidence scores are heuristic averages rather than calibrated probabilities.
10. OpenFDA validation is a name lookup, not drug-interaction or dose-safety evidence.

### Dependency and environment issues

- The baseline test run could not collect API/auth tests because `python-dotenv` was not installed in the active interpreter.
- The requirements are a mixture of pinned and minimum versions; reproducible lock files are absent.
- `spacy` is declared, but its language model is downloaded as a separate setup step.
- Tesseract and Poppler are external system dependencies and are not self-contained in Python packaging.
- EasyOCR is heavy and may trigger large first-run downloads.
- The project has no Python packaging metadata, type-check/lint configuration, or pinned CI environment.

### Performance bottlenecks

- EasyOCR initializes a reader lazily but still loads a relatively heavy model.
- OCR calls Tesseract separately for data and full text, which duplicates work.
- Each medicine can trigger an OpenFDA request, with only disk caching as cross-process protection.
- All preprocessing/OCR work is synchronous to request handling and not distributed.
- The batch API processes sequentially.
- Direct vision extraction bypasses deterministic extraction and needs explicit evidence retention.

### Security considerations

- Add strict allowed-origin configuration, secure cookies or short-lived bearer access with rotation if browser-cookies are introduced.
- Reject production startup when JWT secret or database configuration is missing.
- Enforce server-side upload limits and verify decoded dimensions and pixel counts.
- Strip or isolate EXIF metadata and do not persist raw documents indefinitely.
- Add audit events for upload, extraction, override, export, and human review actions.
- Never present safety conclusions as diagnosis or autonomous prescribing guidance.

### Reusable modules

- Document validation and decoding in `src/api.py`.
- Preprocessing operators in `src/preprocessor.py`.
- OCR engine abstraction in `src/ocr_engine.py`.
- Deterministic extraction and confidence heuristics in `src/extractor.py`.
- OpenFDA lookup and cache in `src/validator.py`.
- Authentication/database utilities in `src/auth.py`, `src/auth_routes.py`, and `src/db.py`.
- Existing React review components and API service layer.

## Recommended incremental strategy

1. Add stable Pydantic contracts and deterministic safety/rule modules.
2. Introduce OCR ensemble and evidence results without replacing existing engine classes.
3. Add drug normalization with explicit aliases and provenance.
4. Add a rule engine and RAG interface behind an agent orchestration service.
5. Expose human-review state and uncertainty in the API and UI.
6. Add calibrated evaluation datasets and measured baselines.
7. Add deployment hardening, observability, and reproducible experiment configuration.

