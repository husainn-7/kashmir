# KASHMIR

## Global Islamic Knowledge Hub

**Knowledge is an Amanah.**

Preserving Knowledge. Serving Humanity.

Free Forever. No Advertisements. No Subscriptions.

## Overview

KASHMIR is an AI-assisted multilingual Islamic knowledge research platform built around source-based retrieval of Prophetic narrations. It combines traditional textual preservation with modern information retrieval technology.

## Development Status

Version: v0.3.0-alpha

Local research prototype. Software distribution is separate from religious corpus publication. Independent scholarly verification is deferred, and public religious-content deployment remains blocked.

## Core Features

- Six major Hadith collections
- Retrieval across 15 target languages with varying coverage
- Original Arabic source preservation
- English companion translations where compatible
- Multilingual source-attributed translations
- Keyword search using SQLite FTS5
- AI-assisted semantic reranking using local embeddings
- Attributed scholarly grading and source provenance
- Responsive emerald-and-gold web interface
- Voluntary Durood reminder before searching
- Local-first architecture

## Engineering Achievements

| Metric | Result |
|---|---:|
| Imported database records | 342,016 |
| Additional HadeethEnc records | 14,417 |
| Attributed grading entries | 531,870 |
| Reference narration candidates | 33,956 |
| Arabic-containing datasets compared | 18 |
| Strong textual similarity | 91.57 percent |
| Translation metadata correspondence | 99.10 percent |
| Embedding dimensions | 1,024 |
| Regression tests passed | 110 |
| Database fidelity errors detected | 0 |
| Approved automatic replacements | 0 |

These figures include overlapping source records and translations. They do not represent unique or independently verified Hadith. Similarity and metadata correspondence are not religious verification.

## Architecture

    Web Interface
        FastAPI Application
            Keyword Retrieval - SQLite FTS5
            AI Reranking - Ollama and Qwen3 Embedding
            Arabic and English Correspondence
            Source Evidence and Grading Attribution
                Local Source Database
                Local Search Index
                Verification and Release Safeguards

## Technology Stack

- Python 3.12
- FastAPI and Uvicorn
- SQLite and FTS5
- Ollama and Qwen3 Embedding
- NumPy and RapidFuzz
- HTML, CSS and JavaScript
- Pytest

## Source Providers

- Fawaz Hadith API
- AhmedBaset Hadith JSON
- OpenITI
- HadeethEnc

Source texts, translations and scholarly annotations remain subject to their respective rights and attribution requirements.

## Religious Safeguards

KASHMIR does not generate Hadith, fabricate translations, issue fatwas or determine religious authenticity. AI assists retrieval and ranking only. Original imported records remain preserved. Proposed textual corrections are not automatically approved.

This system can make mistakes. Kindly seek guidance from qualified Islamic scholars in case of doubt.

## Running Locally

Requirements: Python 3.12, prepared local source datasets and search indexes, and Ollama with the configured embedding model for AI-assisted search.

    python -m pip install -r requirements.txt
    python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --no-proxy-headers

Open http://127.0.0.1:8000 in a browser.

The repository does not include the local religious corpus or generated databases. Installing dependencies alone is insufficient for corpus-backed retrieval.

## Testing

    python -m pytest tests -q

Some tests require the prepared local research environment.

## Known Limitations

- Independent scholarly verification has not been completed.
- Complete collection and translation coverage has not been established.
- Seven target languages use selected narrations with partial coverage.
- Some source records contain unresolved textual or metadata defects.
- AI-assisted search reranks keyword candidates rather than searching the entire corpus semantically.
- Religious corpus publication remains blocked pending verification and redistribution clearance.

## Mission

To make Islamic knowledge more accessible while respecting its authenticity, scholarly heritage and religious responsibility.

## Commitment

**Free Forever. No Advertisements. No Subscriptions.**

## Software Licence

KASHMIR is source-available under the KASHMIR Non-Commercial Software Licence v1.0. Commercial exploitation is restricted. See LICENSE for details. Third-party content and dependencies remain subject to their respective licences.
