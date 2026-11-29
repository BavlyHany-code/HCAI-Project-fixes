# Medication Safety Literacy Assistant

**Understand the leaflet. See the source. Know when to ask a professional.**

A student Human–AI Interaction project for patients and general medication users. The HAI principle is **Explainability**: an answer is grounded in leaflet text and returned with source sections and supporting wording.

| Project detail | Value |
|---|---|
| Team | Team 1 |
| Track | Health Information Navigator |
| HAI principle | Explainability |
| Milestone | Weeks 8–9, Milestone 4 |
| Intended users | Patients and general medication users |
| Sample medicine | Examplamine, a fictional medicine for training |

## What the application does

- Explains wording in pasted leaflet text or a selectable-text PDF.
- Retrieves relevant source passages and shows citations and supporting quotes.
- Answers in Arabic or English, with Egyptian Arabic response guidance.
- Routes dose, diagnosis, treatment, and urgent symptom requests to a safety message.
- Lets users select a configured model provider and model. Provider credentials remain on the backend.
- Provides onboarding, quick replies, glossary, read-aloud, text-size, contrast, and answer feedback controls.

This is an educational prototype, not a medical device. It does not diagnose, prescribe, recommend changing a prescribed dose, or decide whether a person should start or stop a medicine. For personal medical decisions, contact a pharmacist or doctor. For severe symptoms, seek emergency help.

## Architecture

The application is a small FastAPI service and a single-page HTML/JavaScript interface. It uses clear modules without adding a database for leaflets.

- Browser interface: bilingual UI, temporary leaflet state, question flow, source display, feedback.
- FastAPI app: validates requests, coordinates the safety, retrieval, provider, and citation steps.
- PDF processor: validates and extracts PDF text in memory; preserves page markers.
- Safety module: deterministic English and Arabic rules for urgent and out-of-scope requests.
- Retrieval module: BM25-style lexical ranking with a small Arabic/English synonym map.
- Model service: provider adapters for Groq, OpenAI, Anthropic, and OpenAI-compatible services.
- Configuration: environment loading and provider/model defaults are centralized in `config.py`.
- SQLite feedback file: stores feedback metadata only; it does not store leaflets or questions.

See ARCHITECTURE.md for API contracts, privacy boundaries, and the data lifecycle.

## Leaflet and privacy behavior

Users may paste text or upload a PDF up to 10 MB. PDFs must contain selectable text. Password-protected, damaged, empty, and image-only PDFs are rejected with an explanation. OCR is not included.

The PDF is processed in memory and is not saved to the project or feedback database. Extracted text is held in the current browser page only; it is not written to localStorage or sessionStorage. Refreshing or closing the page discards that page state. For a model answer, the browser sends the leaflet text to the backend; the backend sends only retrieved passages, along with the question, to the selected model provider. Use only public, fictional, or synthetic leaflet content.

## Install and run on Windows

1. Create and activate a virtual environment:

    py -3 -m venv .venv
    .\.venv\Scripts\Activate.ps1

2. Install dependencies:

    python -m pip install --upgrade pip
    pip install -r requirements.txt

3. Copy .env.example to .env and configure the default provider:

    Copy-Item .env.example .env
    notepad .env

Set LLM_PROVIDER, LLM_API_KEY, and MODEL_NAME for the default provider. To offer other providers in the UI, add their provider-specific keys: GROQ_API_KEY, OPENAI_API_KEY, ANTHROPIC_API_KEY, and/or OPENAI_COMPATIBLE_API_KEY. The generic LLM_API_KEY is used only for the configured default provider. For an OpenAI-compatible endpoint, also set LLM_BASE_URL. Restart the server after changing .env.

Never commit .env or show its contents in screenshots. The repository ignores it.

4. Start the backend:

    python -m uvicorn app:app --reload

Open the app at http://127.0.0.1:8000/. API health is at http://127.0.0.1:8000/health and interactive documentation is at http://127.0.0.1:8000/docs.

## Verification

Offline checks do not require a model key:

    python test_backend.py
    python milestone4_checks.py

test_backend.py checks existing safeguard, fallback, citation, retry, and error behavior with a fake model response. milestone4_checks.py checks PDF parsing and rejection behavior using a repository leaflet, page markers, Arabic retrieval and safety, provider key selection, prompt injection wording, and out-of-scope fallback.

A live model smoke check is available after starting the server and configuring a valid key:

    python test_first_call.py

Live-provider results depend on network access, account credits, and provider model availability. Offline checks are not proof of live model output quality.

## API routes

| Method | Route | Purpose |
|---|---|---|
| GET | / | Serves the interface |
| GET | /health | Reports the default provider and model |
| GET | /providers | Lists model providers |
| GET | /models?provider=groq | Lists suggested model IDs |
| GET | /sample | Returns the fictional Examplamine leaflet |
| POST | /extract-pdf | Validates and extracts PDF text in memory |
| POST | /chat | Applies safety rules, retrieval, model generation, and citation checks |
| POST | /feedback | Stores a feedback reason and answer ID, not leaflet text |

POST /extract-pdf accepts multipart form data with a file field. The limit is 10 MB and 100 pages. PDFs without selectable text need OCR before this app can use them.

POST /chat accepts JSON fields message, leaflet_text, language, level, and optional provider and model. It returns a status and reply; grounded answers also include source chunks, quotes, and an answer ID.

## Current limitations and assessment evidence

- Retrieval is lexical BM25-style matching with hand-maintained synonyms; it is not embedding-based and may miss paraphrases.
- Arabic support includes normalization, selected Egyptian/MSA vocabulary, bilingual UI strings, and response-language instructions. It has not been evaluated broadly enough to claim fluent or complete Arabic coverage.
- Safety checks are deterministic patterns, not clinical review or a comprehensive medical safety system.
- PDF image OCR is not implemented.
- The original Week 6–7 test set and accessibility plan were not included in this repository checkout. Do not substitute newly written checks for the course's original IDs.
- The automated offline checks do not measure live model answer quality, keyboard-only task completion, or screen-reader behavior. Those require separate live/manual evidence.

## Project files

| File | Responsibility |
|---|---|
| app.py | FastAPI routes, orchestration, validation, citations, feedback metadata |
| config.py | Environment-backed provider, model, and logging defaults |
| index.html | Bilingual chat interface and temporary browser state |
| document_processing.py | PDF validation and extraction |
| retrieval.py | Multilingual lexical retrieval |
| safety.py | Medical-safety routing |
| model_service.py | Provider adapters and backend API-key resolution |
| .env.example | Safe provider configuration template |
| requirements.txt | Python dependencies |
| test_backend.py | Offline regression checks |
| milestone4_checks.py | Week 8–9 offline regression checks |
| test_first_call.py | Optional live-model smoke test |
| ARCHITECTURE.md | System boundaries and data lifecycle |

## Safety reminder

Examplamine is fictional. Do not use the prototype to make real medicine decisions, and do not submit real patient information or private health details.
