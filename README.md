# Doctor Prescription OCR System

## MedDoc Agent extension

This repository now includes an initial evidence-aware MedDoc Agent stage:

- explicit Pydantic contracts for normalized medicines, findings, evidence, uncertainty, and audit metadata;
- deterministic alias normalization;
- conservative dosage, frequency, missing-evidence, duplicate, and unknown-medicine checks;
- source-linked RxNorm and OpenFDA reference records;
- human-review routing for low-confidence or insufficient-evidence results;
- `/ocr` responses include a `meddoc` object, and `/meddoc/analyze` accepts structured extraction fields for focused analysis.

MedDoc output is not a diagnosis or prescribing recommendation. It is designed to support human review and must not be used for autonomous clinical decisions.

Production-minded prescription digitization pipeline that converts prescription images or PDFs into structured, validated clinical data using computer vision, OCR, NLP, medicine validation, and an interactive React review workspace.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?style=flat&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?style=flat&logo=react&logoColor=black)
![OpenCV](https://img.shields.io/badge/OpenCV-Image_Processing-5C3EE8?style=flat&logo=opencv&logoColor=white)
![Tesseract](https://img.shields.io/badge/Tesseract-OCR-red?style=flat)
![OpenFDA](https://img.shields.io/badge/OpenFDA-Drug_Validation-blue?style=flat)
![Tests](https://img.shields.io/badge/Tests-pytest-0A7EA4?style=flat)

> Medical safety note: this is an engineering prototype for OCR-assisted prescription review. It is not a clinical decision system and should not be used for patient care without professional validation, privacy review, audit logging, security hardening, and regulatory assessment.

**Doctor Prescription OCR System** is a full-stack document-processing application that turns scanned or photographed prescriptions into structured, reviewable data. It combines a React/Vite client with a FastAPI service and a Python OCR pipeline: users upload a prescription, the system corrects image quality, extracts text and medication fields, adds confidence and validation signals, and presents the result for human review and export.

The engineering challenge is not simply recognizing text. Prescription images can be noisy, handwriting can be ambiguous, and medication details must not be presented with false certainty. The pipeline therefore applies image-quality checks, uses confidence-aware OCR fallback, preserves field-level confidence, and routes uncertain MedDoc results to human review. Deterministic checks make warnings explainable; optional LLM extraction/refinement and cloud data integrations extend the pipeline without being required for local use.

**Short interview pitch:** “I built an end-to-end prescription digitization workflow with a React review UI, authenticated FastAPI APIs, and a confidence-aware Python OCR pipeline. It handles image preprocessing, OCR fallback, structured extraction, medicine validation, explainable safety checks, and synchronous or background batch processing. I also added optional S3 archiving and Spark batch analytics, while keeping uncertain clinical data explicitly in a human-review workflow.”

## Why This Project Stands Out

Paper prescriptions are still common in healthcare workflows, but the downstream process is usually manual: pharmacists, front-desk teams, and clinical staff read the image, transcribe medication details, and reconcile drug names by hand. This project demonstrates how that workflow can be converted into an auditable software pipeline:

1. Authenticate users and accept image or PDF uploads.
2. Normalize noisy scans with OpenCV preprocessing and run quality checks.
3. Extract text with Tesseract and confidence-aware EasyOCR fallback.
4. Parse patient, prescriber, diagnosis, and medication details into structured JSON.
5. Validate medicine names and generate evidence-aware review findings.
6. Let a reviewer inspect, edit, and export results in the React workspace.
7. Process batches synchronously or as background jobs, with optional S3 storage and Spark analytics.

The result is not just OCR text. It is a full-stack document intelligence workflow with authentication, persistence, quality gates, confidence metadata, batch processing, and a human-review interface.

## Core Capabilities

| Area | Implementation |
| --- | --- |
| Authentication and history | Registration and login, hashed passwords, JWT bearer authentication, MongoDB-backed users and extraction history |
| Input handling | JPG, PNG, JPEG, and first-page PDF uploads with format and file-size validation |
| Image preparation | EXIF orientation correction, resizing, grayscale conversion, CLAHE contrast enhancement, denoising, deskewing, adaptive thresholding, and morphology |
| Quality gates | Minimum-DPI checks, blur warnings, black-image rejection, and preprocessing confidence metadata |
| OCR | Tesseract primary engine with confidence-aware EasyOCR fallback; raw text, word boxes, engine, and confidence metadata |
| Structured extraction | Patient, age, doctor, date, diagnosis, notes, medicines, dosage, frequency, and duration with field-level confidence |
| Medicine validation | OpenFDA lookup, disk-backed caching, fuzzy correction suggestions, and flagged unknown medicines |
| MedDoc review | Typed Pydantic contracts, medicine alias normalization, local source-linked RxNorm/OpenFDA evidence, deterministic completeness/ambiguity/duplicate checks, uncertainty assessment, audit metadata, and human-review routing |
| Optional LLM support | OpenAI, NVIDIA NIM, or Ollama refinement; direct vision extraction for supported OpenAI/Ollama vision models |
| API and batch processing | FastAPI health, single OCR, synchronous batch, background batch/status, history, and MedDoc analysis endpoints |
| Review UI | React/Vite upload and batch queue; configurable preprocessing and LLM settings; image comparison; editable structured fields and medicines; confidence gauges; raw-text highlighting; JSON and text exports |
| Optional data platform | Encrypted S3 archives for uploaded inputs and OCR results; Spark summaries for background batches, optionally archived to S3 |
| Operational safeguards | Request IDs, rate limiting, upload and batch-size limits, typed response contracts, error reporting, and pytest coverage |

### End-to-end workflow

```text
Register / log in
      |
      v
Upload prescription image or PDF
      |
      v
Validate format, size, and image quality
      |
      v
Preprocess image -> Tesseract -> EasyOCR fallback when confidence is low
      |
      v
Extract fields -> normalize medicines -> validate against references
      |
      v
Build confidence, evidence, uncertainty, and deterministic review findings
      |
      v
Review and edit in React -> export JSON/text -> persist extraction history
      |
      +---- Optional: archive inputs/results in S3
      +---- Optional: summarize background batch results with Spark
```

### Engineering highlights

- **Confidence-aware pipeline:** quality metadata and OCR confidence inform fallback and review rather than treating every extraction as equally reliable.
- **Explainable review signals:** deterministic medicine checks and evidence references produce structured findings and explicit uncertainty reasons.
- **Human-in-the-loop safety:** low-confidence, incomplete, or ambiguous results are routed for review; the output is not a diagnosis or treatment recommendation.
- **Flexible deployment:** local OCR remains usable without AWS or Spark; S3 and Spark are opt-in integrations.
- **Full-stack ownership:** the project connects authentication, API design, OCR/NLP, persistence, async batch workflows, and an interactive frontend.

## Architecture

```text
Image/PDF Upload
    |
    v
FastAPI Validation & Auth Layer
    - JWT token authorization (Depends)
    - file type and size checks
    - request ID middleware
    - rate limiting
    - EXIF/PDF decoding
    |
    v
OpenCV Preprocessing
    - resize
    - CLAHE contrast
    - denoise
    - deskew
    - adaptive threshold
    - morphology
    |
    v
OCR Pipeline
    - Tesseract primary OCR
    - EasyOCR fallback on low confidence
    - word boxes and confidence scores
    |
    v
Extraction Layer
    - patient/doctor/date extraction
    - medicine instruction parsing
    - confidence scoring
    - optional LLM refinement
    |
    v
Validation Layer
    - OpenFDA search
    - disk-backed cache
    - fuzzy suggestions
    |
    v
Database Persistence (MongoDB Atlas)
    - Save validated OCR extractions per user
    |
    v
React Review Workspace / JSON API Response
```

### Optional AWS S3 and Apache Spark

The local workflow remains the default. To enable S3 archiving and Spark batch summaries, install the optional dependencies:

```bash
pip install -r requirements-integrations.txt
```

Configure S3 with `AWS_S3_BUCKET` and the standard AWS credential provider chain (for example, an IAM role). `AWS_REGION` is optional if `AWS_DEFAULT_REGION` is set. Objects are written under `prescriptions/{user_id}/...`; uploaded originals and OCR JSON results use S3 server-side encryption (SSE-S3 by default). Set `AWS_S3_KMS_KEY_ID` to use SSE-KMS. Configure private bucket access, least-privilege IAM policies, and appropriate retention/lifecycle rules before storing real prescription data.

Set `SPARK_MASTER` to a Spark master URL (for example, `local[*]` for local development or your cluster master URL) to enable Spark aggregation for `/batch` jobs. The job status response includes success/failure counts, average OCR confidence, and medicine count; when S3 is enabled, the analytics JSON is also stored alongside the job's objects. PySpark requires a compatible Java runtime, and cluster workers must be configured for your deployment. If the integrations are not configured, existing OCR behavior is unchanged; if an enabled integration fails, the affected request/job reports the error rather than silently falling back.

Environment variables:

| Variable | Purpose |
| --- | --- |
| `AWS_S3_BUCKET` | Enables archiving uploaded inputs and OCR results |
| `AWS_REGION` / `AWS_DEFAULT_REGION` | AWS region for the bucket |
| `AWS_S3_KMS_KEY_ID` | Optional KMS key; defaults to S3-managed SSE-S3 encryption |
| `SPARK_MASTER` | Enables Spark batch analytics using this Spark master |

## Example API Response

```json
{
  "request_id": "7e9f6e9a-1c58-45c8-9c4b-7c3c38edb29e",
  "extracted_fields": {
    "patient_name": "John Doe",
    "patient_age": "45",
    "date": "12/05/2026",
    "doctor_name": "Dr. Alice Smith",
    "diagnosis": "Hypertension",
    "notes": "Review after one month",
    "medicines": [
      {
        "name": "Amlodipine",
        "dosage": "5mg",
        "frequency": "Once daily",
        "duration": "30 days",
        "confidence": 0.7,
        "confidences": {
          "name": 0.9,
          "dosage": 0.95,
          "frequency": 0.95,
          "duration": 0.0
        }
      }
    ],
    "confidences": {
      "patient_name": 0.9,
      "patient_age": 0.95,
      "date": 0.95,
      "doctor_name": 0.9,
      "diagnosis": 0.85,
      "notes": 0.85,
      "medicines": 0.7
    }
  },
  "ocr": {
    "raw_text": "Patient: John Doe\nAge: 45\nRx Tab Amlodipine 5mg OD for 30 days",
    "confidence": 86.4,
    "engine_used": "tesseract",
    "word_boxes": []
  },
  "medicine_validation": {
    "valid": true,
    "suggestions": ["AMLODIPINE"],
    "flagged": [],
    "closest_matches": {}
  },
  "confidence": {
    "ocr": 86.4,
    "preprocessing": 0.82
  }
}
```

## Repository Structure

```text
.
+-- src/
|   +-- api.py                 # FastAPI app, upload validation, batch jobs, static frontend mounting
|   +-- preprocessor.py        # OpenCV preprocessing and quality metadata
|   +-- ocr_engine.py          # Tesseract/EasyOCR engine abstraction and fallback logic
|   +-- extractor.py           # Structured field extraction and confidence scoring
|   +-- validator.py           # OpenFDA validation, caching, fuzzy suggestions
|   +-- llm.py                 # Optional OpenAI, NVIDIA NIM, and Ollama extraction helpers
|   +-- tesseract_config.py    # Local Tesseract path configuration helper
+-- frontend/
|   +-- src/App.jsx            # Main React review workspace
|   +-- src/components/        # Upload, dashboard, sandbox, and common UI components
|   +-- src/services/api.js    # API client
|   +-- package.json           # Vite/React scripts and dependencies
+-- tests/
|   +-- test_api.py            # FastAPI behavior tests
|   +-- test_extractor.py      # Field extraction tests
|   +-- test_preprocessor.py   # Image preprocessing tests
+-- main.py                    # Basic CLI pipeline
+-- main_enhanced.py           # Enhanced CLI with confidence/comparison output
+-- create_sample_prescription.py
+-- config.yaml                # Runtime OCR, preprocessing, API, validation, and LLM settings
+-- requirements.txt           # Python dependencies
+-- QUICK_START.md             # Short setup guide
+-- SETUP.md                   # Detailed environment setup
+-- PROJECT_GUIDE.md           # Learning-oriented architecture notes
```

## Quick Start

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 2. Configure Environment Variables

Create a `.env` file in the root directory and configure MongoDB Atlas and JWT signing:
```bash
cp .env.example .env
# Edit .env with your MONGO_URI and JWT_SECRET settings
```

### 3. Install Tesseract OCR

```bash
# Windows
# Install from: https://github.com/UB-Mannheim/tesseract/wiki

# macOS
brew install tesseract

# Ubuntu/Debian
sudo apt-get install tesseract-ocr
```

### 4. Verify the Environment

```bash
python test_project.py
pytest
```

### 5. Run the API

```bash
uvicorn src.api:app --reload
```

Open `http://127.0.0.1:8000/health` to confirm the backend is running.

### 6. Run the Frontend in Development

```bash
cd frontend
npm install
npm run dev
```

The React app runs through Vite during development. For single-port deployment through FastAPI, build the frontend first:

```bash
cd frontend
npm run build
cd ..
uvicorn src.api:app --reload
```

FastAPI will serve `frontend/dist` at the root path when the build directory exists.

## API Usage

### Health Check

```bash
curl http://127.0.0.1:8000/health
```

### Single Prescription OCR

```bash
curl -X POST http://127.0.0.1:8000/ocr \
  -F "file=@images/sample_prescription.png"
```

### Single OCR With Runtime Settings

```bash
curl -X POST http://127.0.0.1:8000/ocr \
  -F "file=@images/sample_prescription.png" \
  -F "settings={\"preprocessing\":{\"resize_width\":1600,\"deskew\":true},\"llm\":{\"provider\":\"local\"}}"
```

### Synchronous Batch OCR

```bash
curl -X POST http://127.0.0.1:8000/ocr/batch \
  -F "files=@images/rx_1.png" \
  -F "files=@images/rx_2.png"
```

### Asynchronous Batch Job

```bash
curl -X POST http://127.0.0.1:8000/batch \
  -F "files=@images/rx_1.png" \
  -F "files=@images/rx_2.png"

curl http://127.0.0.1:8000/batch/<job_id>
```

## CLI Usage

Generate a sample prescription image:

```bash
python create_sample_prescription.py
```

Run the basic local OCR flow:

```bash
python main.py
```

Run the enhanced CLI flow with confidence reporting and before/after comparison output:

```bash
python main_enhanced.py
```

## Configuration

Most behavior is controlled from `config.yaml`:

```yaml
ocr:
  confidence_threshold: 60
  fallback_engine: easyocr
preprocessing:
  resize_width: 1600
  deskew: true
  denoise: true
api:
  max_file_size_mb: 10
  allowed_formats: [jpg, png, pdf]
  rate_limit_per_minute: 20
validation:
  fuzzy_threshold: 80
  cache_ttl_hours: 24
quality_check:
  min_dpi: 150
  blur_threshold: 100
llm:
  provider: local
  api_key_env: OPENAI_API_KEY
```

The API also accepts a `settings` form field containing JSON, so preprocessing and LLM behavior can be adjusted per request without editing code.

## Optional LLM Modes

The default mode is local and deterministic: OpenCV, OCR, spaCy, regex extraction, and OpenFDA validation. LLM calls are disabled unless configured.

Supported providers:

| Provider | Use case |
| --- | --- |
| `local` | No external LLM calls |
| `openai` | JSON-schema extraction refinement and direct vision extraction |
| `nvidia` | Text-based extraction refinement through NVIDIA NIM-compatible chat completions |
| `ollama` | Local OpenAI-compatible text or vision model endpoint |

Example request-time settings:

```json
{
  "llm": {
    "enabled": true,
    "provider": "openai",
    "model": "gpt-4o-mini",
    "api_key": "YOUR_KEY",
    "mode": "ocr_refinement",
    "clinical_context": "Patient reports fever and throat pain"
  }
}
```

For direct image-to-JSON extraction with a vision-capable model:

```json
{
  "llm": {
    "enabled": true,
    "provider": "openai",
    "model": "gpt-4o-mini",
    "mode": "direct_vision"
  }
}
```

## Testing

```bash
pytest
```

Current automated coverage focuses on:

- API health, request IDs, invalid format rejection, black-image rejection, and batch response shape
- Prescription field extraction across representative OCR text samples
- Confidence score bounds and null handling
- Optional OpenAI refinement behavior through mocked API calls
- Image preprocessing behavior

## Authentication & Persistence

This project features user authentication and persistent database storage utilizing MongoDB Atlas. 

### Features:
- **JWT-Based Authentication**: Registration and login endpoints secure the workspace environment.
- **MongoDB Atlas Persistence**: Extracted prescription OCR results are automatically associated with the authenticated user ID and archived in the `extractions` collection.
- **Review History**: Users can fetch their full history of prescription scans.

### MongoDB Atlas Setup Steps:
1. **Create an Account/Cluster**: Sign up on [MongoDB Atlas](https://www.mongodb.com/cloud/atlas) and deploy a free-tier M0 database cluster.
2. **Configure Network Security**: Add `0.0.0.0/0` or your current IP address to the Atlas Network Access list to authorize remote client connections.
3. **Database Access User**: Create a database user with read and write permissions (Username & Password authentication).
4. **Acquire Connection URI**: Retrieve your database connection string and replace the placeholders in `.env`:
   ```bash
   MONGO_URI=mongodb+srv://<username>:<password>@<cluster>.mongodb.net/prescription_ocr?retryWrites=true&w=majority
   ```

## Engineering Highlights

- Clear separation between API transport, image preprocessing, OCR, extraction, validation, and UI concerns.
- Confidence metadata is preserved throughout the pipeline instead of returning a single opaque result.
- The medicine validator avoids repeated network calls with disk-backed OpenFDA caching.
- The API is designed for operational visibility with request IDs and explicit failure responses.
- The React interface supports human-in-the-loop correction, which is essential for safety-sensitive OCR workflows.
- Runtime configuration makes the system tunable without code edits, useful for comparing OCR and preprocessing strategies.

## Limitations and Responsible Use

- Handwritten prescriptions are inherently ambiguous; low-quality scans can still produce incorrect text.
- OpenFDA validation is strongest for drugs represented in FDA datasets and may not cover all regional brands.
- The implemented user authentication system is basic and lacks advanced features such as email verification, password reset, or rate-limiting on login/register endpoints.
- The project does not implement encryption-at-rest, audit trails, PHI redaction, or production observability.
- LLM modes can improve difficult extraction cases but must be treated as assistive, not authoritative.
- Clinical deployment would require domain expert validation, privacy controls, monitoring, and compliance review.

## Roadmap

- Add role-based access control (RBAC) for reviewer workflows.
- Add FHIR-compatible export format.
- Add queue-backed batch processing with durable job state.
- Add evaluation scripts for measuring extraction accuracy on labeled prescription datasets.
- Add Docker/Compose deployment once environment assumptions are finalized.

## License
MIT. Use, modify, and extend with attribution according to the license terms.
