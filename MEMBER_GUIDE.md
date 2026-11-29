# Member 4 Guide — AI, Retrieval, and Safety

## Snapshot purpose

This is a complete cumulative snapshot based on Member 3. It tightens how evidence is passed to the model and how source quotes are validated, while retaining the project's compact provider and retrieval architecture.

## Member 4 changes

- Sends the question and only the retrieved passages as a structured JSON object, reducing ambiguity when leaflet text contains instruction-like content.
- Makes Egyptian Arabic, Modern Standard Arabic, and mixed Arabic/English response guidance explicit while preserving medicine names and technical terms.
- Requires every answer sentence to end with a valid source chunk citation.
- Binds each exact short quote to a chunk cited in that same sentence, and handles punctuation inside quoted text when splitting sentences.
- Retains deterministic urgent/out-of-scope routing, a bounded retry, and a safe fallback.

## Current limits

Retrieval remains BM25-style lexical search with a small bilingual synonym table; it is not embedding-based. Safety checks are deterministic patterns and are not comprehensive clinical review. The prompt and offline checks do not prove live-model quality, broad Arabic fluency, or medical correctness. Do not claim those results without the original labeled test-set run and user review.

## Essential offline checks run

- `python test_backend.py`: 22 of 22 passed.
- `python milestone4_checks.py`: 15 tests passed.

These are implementation regression checks, not the 40-prompt Week 6–7 evaluation and not a live model evaluation. No live provider call was made in this stage.

## Run

Follow `README.md` to install dependencies and configure a backend provider. Keep keys in `.env`, never in the frontend or screenshots.

## Handoff

Member 5 should start from this cumulative snapshot and use the exact original Week 6–7 prompt IDs for result capture. Record actual outputs and label them honestly; do not treat these offline checks as the course evaluation.
