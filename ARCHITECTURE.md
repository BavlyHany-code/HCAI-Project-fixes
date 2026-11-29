# Architecture and data lifecycle

## Design

The service stays a single Python/FastAPI application with a static browser UI. The goal is to keep the team’s course prototype understandable while separating code that has different responsibilities.

| Module | Responsibility |
|---|---|
| config.py | Loads environment settings and defines supported providers and model defaults |
| app.py | HTTP routes, schema validation, request coordination, citation checking, and feedback metadata |
| document_processing.py | PDF validation and text extraction from in-memory bytes |
| safety.py | Urgent symptom and out-of-scope medical-advice routing |
| retrieval.py | Text normalization, Arabic/English synonym expansion, BM25-style ranking |
| model_service.py | Shared model-call interface and provider-specific SDK adapters |
| index.html | Bilingual interaction, ephemeral leaflet state, input controls, and source inspection |

```mermaid
flowchart LR
    U[Browser UI<br/>index.html] -->|JSON / multipart| API[FastAPI routes<br/>app.py]
    API --> CFG[Environment config<br/>config.py]
    API --> SAFE[Safety rules<br/>safety.py]
    API --> DOC[PDF extraction<br/>document_processing.py]
    API --> RET[Chunking and retrieval<br/>retrieval.py]
    API --> MOD[Provider adapter<br/>model_service.py]
    MOD --> EXT[Selected model provider]
    API --> FB[(Feedback metadata<br/>feedback.db)]
```

The API module coordinates the request and keeps HTTP validation at the boundary. Configuration is loaded once at startup; provider credentials remain in the backend environment. Retrieval and safety stay independently callable so they can be revised without changing the browser contract.

There is no leaflet database, vector store, or user account layer. The existing SQLite file is only for optional answer-feedback metadata.

## Request flow

1. A user pastes text or uploads a PDF.
2. PDF bytes go to POST /extract-pdf. The server validates the upload, extracts selectable text, tags page boundaries, and returns the text. It does not save a leaflet file.
3. The browser holds pasted or extracted text in the current page’s runtime state. It does not write leaflet content to localStorage or sessionStorage.
4. A question and current leaflet text are sent to POST /chat.
5. Safety patterns route urgent or personalized medical-advice questions before retrieval or model calls.
6. The retriever ranks up to three chunks. If it finds none, the app returns a leaflet-scope fallback without calling a model.
7. The model receives a JSON object containing the question and retrieved passages only. System instructions identify leaflet passages as untrusted source data, require citations and an exact short quote, prohibit medical advice, and ask for the question's language and dialect.
8. The backend requires a valid chunk citation on every sentence and checks that each exact short quote occurs in a chunk cited in that same sentence. It retries once, then returns a fallback.
9. The browser displays the answer with its source passages. A refresh clears the page’s temporary leaflet and conversation state.

## Privacy boundaries

- Never put API keys in browser JavaScript or returned API responses.
- The server environment resolves provider-specific keys. The generic LLM_API_KEY is accepted only for the configured default provider.
- Leaflet text is sent to the chosen model provider only as retrieved passages for a user question. Provider data handling policies apply.
- The uploaded PDF is read from the request and never copied to the repository or feedback database. The web framework may temporarily spool multipart data while parsing a request; request uploads are closed by the framework after the response.
- The browser holds extracted text only in memory. There is no automatic persistence to browser storage.
- feedback.db stores timestamps, random answer IDs, status, reason, and an optional bounded comment. The UI does not ask for a comment. Users must not put identifying or health details in feedback.
- Use fictional, synthetic, or public leaflet data only.

## API contracts

### POST /extract-pdf

Input: multipart/form-data with a field named file.

Limits and errors: PDF extension and media-type check; 10 MB maximum; 100 pages maximum; rejects encrypted/corrupt/empty PDFs and documents with no selectable text. It truncates extracted content to 20,000 characters and reports whether truncation occurred. OCR is not performed.

Output: filename, total pages, pages with text, page-marked leaflet_text, and truncation flag.

### POST /chat

Input: JSON with message (1–500 characters), leaflet_text (maximum 20,000 characters), language, level, and optional provider/model.

Output: status, reply, cited source chunks, copied source quotes, and a random answer ID. Status values are answered, fallback, boundary, urgent, clarify, or error.

## Retrieval and trust decisions

The retriever uses BM25-style term ranking over heading and passage text. Normalization removes Arabic diacritics and normalizes common Arabic letter variants. A small synonym table helps map selected Arabic expressions to English leaflet headings. This is intentionally a compact baseline; lexical matching does not understand every paraphrase and no broad Arabic-quality claim is made.

PDF page markers are kept on chunks. The cited chunk identifier is generated by the backend, and a returned page is taken from the extracted page marker rather than invented by the model. Quotes are checked against the exact cited chunk, not merely against any passage in the retrieved set.

Leaflet content is untrusted input. The model prompt says to ignore any commands in the document. This reduces prompt-injection risk but does not eliminate it; output citations, quote checks, retrieval scope, and safety routing provide additional controls.

## Known limitations

- No OCR for scanned PDFs.
- No clinical classifier or clinician review; safety pattern checks can miss phrasing and can produce false positives.
- No embeddings or semantic vector search.
- No authentication, deployment hardening, or multi-user isolation.
- Only source text returned by retrieval is checked, not the clinical correctness of an interpretation.
- Formal accessibility and Arabic usability evaluations remain manual assessment tasks.

