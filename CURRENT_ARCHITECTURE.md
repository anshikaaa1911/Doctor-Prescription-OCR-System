# Current Architecture

## Runtime

```text
React/Vite
    |
    v
FastAPI
    |-- JWT/auth middleware
    |-- upload validation
    |-- in-memory batch state
    v
Image/PDF Decoder
    v
OpenCV Preprocessor
    v
OCR Pipeline
    |-- Tesseract
    `-- EasyOCR fallback
    v
Prescription Extractor
    |-- regex
    |-- spaCy PERSON entities
    `-- optional LLM/VLM refinement
    v
OpenFDA/Fuzzy Validator
    v
MongoDB
```

## Module responsibilities

| Module | Responsibility |
|---|---|
| `src/api.py` | HTTP API, upload validation, orchestration, persistence, and batch state |
| `src/preprocessor.py` | document image normalization and quality metadata |
| `src/ocr_engine.py` | engine abstraction, Tesseract/EasyOCR fallback |
| `src/extractor.py` | text-to-prescription-field parsing |
| `src/llm.py` | optional external/local language-model enrichment |
| `src/validator.py` | medicine-name validation and fuzzy correction |
| `src/auth.py` | password and JWT primitives |
| `src/auth_routes.py` | registration/login and current-user dependency |
| `src/db.py` | MongoDB collection access |
| `frontend/src` | interactive review and visualization |

## Existing contracts

- `/health` is public and returns service status.
- `/ocr` accepts a multipart image/PDF and authenticated user context.
- `/ocr/batch` performs synchronous batch processing.
- `/batch` queues in-process background work.
- `/history` reads persisted extractions for the current user.
- `/auth/register` and `/auth/login` issue JWT bearer tokens.

## Known architectural gaps

The current pipeline is a monolithic orchestration function rather than independently validated agents. It does not maintain an evidence graph, separate normalized entities from raw OCR entities, or model the distinction between insufficient evidence and high-risk/low-confidence findings. Safety outputs are coupled to generic medicine-name validation.

