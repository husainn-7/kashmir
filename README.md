# KASHMIR

## Global Islamic Knowledge Hub

**Knowledge is an Amanah.**

Preserving Knowledge. Serving Humanity. Free Forever.

## Overview

KASHMIR is a multilingual Islamic knowledge research platform designed to provide access to Prophetic narrations through source-based retrieval and AI-assisted ranking.

## Development Status

Version: v0.1.0-alpha

Private research prototype. Public release is blocked pending independent scholarly verification and redistribution clearance.

## Key Features

- Six major Hadith collections
- Retrieval support across 15 languages with varying coverage
- Original Arabic source preservation
- English as the default accompanying translation where compatible
- Source-attributed multilingual translations
- Keyword and AI-assisted retrieval
- Attributed scholarly grading
- Source provenance and version tracking
- Responsive web interface
- Voluntary Durood reminder before searching

## Technology Stack

- Python
- FastAPI
- SQLite and FTS5
- Ollama
- Qwen3 Embedding
- HTML, CSS and JavaScript
- Pytest

## Engineering Milestones

- 342,016 original database source records
- 14,417 additional HadeethEnc source records
- 15 target languages tested for basic retrieval
- 60 existing automated tests passed
- 1024-dimensional embeddings

These figures represent source records, including overlapping narrations and translations, not unique verified Hadith.

## Religious Safeguards

KASHMIR does not generate Hadith, invent translations, issue fatwas or independently determine Hadith authenticity. AI is used for retrieval and ranking only. Original source texts are preserved. Uncertain translation associations are not automatically accepted.

## Data Sources

- Fawaz Hadith API
- AhmedBaset Hadith JSON
- OpenITI
- HadeethEnc

All source content remains subject to its respective rights, attribution requirements and verification status.

## Running Locally

With the required dependencies, source databases and search indexes prepared:

    python -m uvicorn api.main:app --host 127.0.0.1 --port 8000

Open http://127.0.0.1:8000 in a browser.

## Testing

    python -m pytest tests -q

## Limitations

Complete collection and translation coverage has not been established. Independent scholarly verification remains pending. Some source records contain defects or unresolved textual differences. Local source datasets are not included in the repository.

## Mission

To make Islamic knowledge more accessible while respecting its authenticity, scholarly heritage and religious responsibility.

## Commitment

Free Forever.

