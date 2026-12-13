# Research and Competitive Analysis

## Scope

This document distinguishes published findings and product claims from repository-local experiments. No competitive advantage or technical novelty should be claimed until the named components are implemented and evaluated.

## Relevant approaches

| Domain | Representative published work/system | Typical architecture/dataset | Reported or accepted evaluation | Benefits | Limits |
|---|---|---|---|---|---|
| Handwritten text recognition | Flor et al. introduced TrOCR for sequence modeling with image transformers ([microsoft/TrOCR](https://huggingface.co/docs/transformers/model_doc/trocr)); common benchmarks include IAM and RIMES | End-to-end vision encoder plus autoregressive text decoder | CER/WER | Strong visual language modeling | General text models may not transfer to dense medical abbreviations |
| Medical OCR | Google Cloud Vision and Microsoft Azure AI Document Intelligence provide layout-aware OCR; open datasets include [IAM](https://fki.tic.heia.iic.ethz.ch/databases/iam-handwriting-database) and [FUNSD](https://guillaumejaume.github.io/FUNSD/) | Foundation OCR plus layout models | CER/WER and layout accuracy | Layout awareness and robust production APIs | Proprietary limitations, cost, and domain calibration |
| Biomedical NER | PubMedBERT ([microsoft/BiomedNLP-PubMedBERT](https://huggingface.co/microsoft/BiomedNLP-PubMedBERT)) and BioClinicalBERT ([emilyalsentzer/Bio_ClinicalBERT](https://huggingface.co/emilyalsentzer/Bio_ClinicalBERT)) | Transformer encoders fine-tuned on biomedical or clinical annotations | Entity F1 on NCBI-disease, BC5CDR, i2b2, and similar datasets | Strong pretrained biomedical representations | Prescription abbreviations and layout remain domain-specific |
| Drug normalization | RxNorm ([NLM RxNorm API](https://lhncbc.nlm.nih.gov/RxNav/APIs/RxNormAPIs.html)) and NLM RxNav | Terminology identifiers for drugs and ingredients | Reproducible normalization benchmarks | Standardized identifiers and relationships | API/country coverage and exact string ambiguity |
| Drug interactions | OpenFDA drug labeling and RxNorm-related drug information; [DailyMed](https://dailymed.nlm.nih.gov/dailymed/) | Structured labels and terminology | Interaction data provenance and retrieval evaluation | Public, inspectable evidence | Label data is not a complete patient safety decision system |
| Dosage anomaly | Rule engines and medication reconciliation systems | Range, unit, frequency, route, and age/renal checks | Precision/recall against reviewed cases | Deterministic and auditable | Local data can be sparse; patient data is required for clinical risk checks |
| Medical RAG | Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, NeurIPS 2020 ([arXiv](https://arxiv.org/abs/2005.11401)) | Dense retrieval plus a grounded generator | Retrieval recall/precision, NLG metrics, citation accuracy | Grounds answers in retrieved evidence | Retrieval can be noisy and citation style does not prove validity |
| Agentic AI | ReAct: Yao et al., *ReAct: Synergizing Reasoning and Acting in Language Models*, ICLR 2023 ([arXiv](https://arxiv.org/abs/2210.03629)); LangGraph-style orchestration | Plan/tool/observe loops | Task success and tool correctness | Explicit stage control | Extra latency and unnecessary prompt-driven decisions |
| Uncertainty | Guo et al., *On Calibration of Modern Neural Networks*, ICML 2017 ([arXiv](https://arxiv.org/abs/1706.04599)) | Temperature scaling and calibration evaluation | ECE, Brier score, reliability diagrams | Distinguishes confidence from accuracy | Calibration requires held-out, representative data |
| Human-in-the-loop | NIST AI RMF and [human-centered AI guidance](https://www.nist.gov/itl/ai-risk-management-framework) | Override, review, escalation, audit | Review completion, override rate, error interception | Keeps consequential decisions with accountable people | Requires usable UX and governance |

## Potential technical contribution

A defensible contribution would be: **an uncertainty-aware hybrid pipeline that combines OCR ensemble results, deterministic entity parsing, medication normalization, deterministic safety rules, and evidence-retrieval validation before routing a result to acceptance or human review**.

This becomes a genuine contribution only after it demonstrates:

1. statistically meaningful extraction improvement over the repository baseline,
2. improved retrieval or evidence support,
3. calibrated review-routing,
4. reduced unsupported safety claims,
5. reproducible latency and resource measurements.

Novelty must not be inferred solely from combining existing tools.

## Evaluation plan

- 50–100 locally annotated prescriptions.
- OCR baseline: Tesseract.
- OCR candidate: Tesseract plus EasyOCR ensemble or confidence-aware fallback.
- Extraction baseline: existing regex/spaCy code.
- Safety baseline: existing medicine-name validation only.
- Metrics: CER, WER, entity F1, dosage exact match, normalization accuracy, drug-rule precision/recall, retrieval recall@k, ECE, Brier score, unsupported claim rate, p50/p95 latency, cost/request.

