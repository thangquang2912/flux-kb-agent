---
name: flux-kb-agent
description: Project-specific conventions, architecture, module boundaries, Gemini File Search Store delta-sync contract, environment variables, and GCP deployment checklist for flux-kb-agent. Use whenever modifying code, tests, Dockerfiles, or docs in this repository.
---

# Skill: flux-kb-agent

> Applies to: `main.py`, `ask_bot.py`, `src/**`, `tests/**`, `Dockerfile`, `deploy/**`, `.env.sample`, `README.md`

## Purpose and scope

Defines the architecture, strict module boundaries, Gemini File Search Store API contract, and delivery constraints for `flux-kb-agent` — a containerized pipeline that scrapes public Help Center articles, normalizes them into clean Markdown, performs stateless delta sync into a Google Gemini File Search Store, and runs as a daily Cloud Run Job on GCP.

When generic guidance in `ai-services/` (such as FastAPI scaffolding) differs from this CLI/batch-job structure, **this skill governs**.

---

## Architecture & Data Flow

```text
Zendesk Help Center API (support.optisigns.com)
        │  GET /api/v2/help_center/en-us/articles.json (paginated)
        ▼
  src/scraper.py       Fetches >=30 published articles (+ ensures YouTube article)
        │
        ▼
  src/converter.py     HTML -> Clean Markdown (headings, code blocks, relative links)
        │              Prepends Title + "Article URL: <html_url>" + Updated At
        │              Computes SHA-256 content_hash; writes docs/<slug>.md
        ▼
  src/delta.py         Compares scraped articles vs. Gemini store custom_metadata
        │              Classifies each article: added | updated | skipped
        ▼
  src/uploader.py      google-genai File Search Store API (programmatic only):
        │              • upload_to_file_search_store() + white_space_config chunking
        │              • custom_metadata: article_id, content_hash, updated_at, url
        │              • delete(force=True) stale docs before re-uploading updates
        │              • polls async operations until done; counts files & chunks
        ▼
  src/reporter.py      Logs added / updated / skipped + files_embedded / chunks_embedded
        │              Optionally uploads last_run.log to public-read GCS object
        ▼
     main.py           Orchestrates end-to-end run and exits 0 on success
```

---

## Module Boundaries

Each file under the root and `src/` has a single, clear responsibility:

| Path | Responsibility | Must NOT do |
|---|---|---|
| `src/config.py` | Load & validate env vars into a typed config dataclass; resolve `API_KEY` / `GEMINI_API_KEY`. | Make network calls or mutate filesystem state at import time. |
| `src/scraper.py` | Paginate Zendesk Help Center API with timeouts/retries, filter non-draft articles with non-empty bodies, ensure >=30 articles (and include YouTube article). | Parse/convert HTML to Markdown or touch Gemini APIs. |
| `src/converter.py` | Strip `<script>`, `<style>`, nav/ad noise; convert HTML to ATX Markdown preserving headings, code blocks, lists, and relative links; prepend `Article URL:` header; compute SHA-256 hash and write `docs/<slug>.md`. | Call external APIs or implement delta diffing. |
| `src/delta.py` | Pure functions comparing scraped `Article` records against existing store `RemoteDoc` records by `article_id` and `content_hash` to produce `added`, `updated`, and `skipped` sets. | Perform I/O, HTTP calls, or SDK mutations (keep 100% pure for unit testing). |
| `src/uploader.py` | Interact with `google-genai` `file_search_stores`: get/create store, list documents and parse `custom_metadata`, upload with `chunking_config`, delete stale documents (`force=True`), poll `operations.get`, and report embedded file/chunk counts. | Scrape articles or format HTML. |
| `src/reporter.py` | Format structured run summary (`added`, `updated`, `skipped`, `files_embedded`, `chunks_embedded`) and optionally write `last_run.log` to GCS (`GCS_LOG_BUCKET` / `GCS_LOG_OBJECT`). | Fail silently without logging context. |
| `main.py` | CLI/Docker entrypoint wiring `config -> scraper -> converter -> uploader/delta -> reporter`, returning exit code `0` on success and non-zero on fatal failure. | Embed business logic that belongs in `src/`. |
| `ask_bot.py` | Verification helper querying the configured Gemini File Search Store with the verbatim OptiBot system prompt. | Bypass the File Search Store tool or modify the verbatim prompt. |

---

## Environment Variable Contract

Every variable below must be documented in `.env.sample` with safe placeholder values:

| Variable | Default / Required | Purpose |
|---|---|---|
| `API_KEY` | Required (or `GEMINI_API_KEY`) | Primary API key env var so `docker run -e API_KEY=...` works out of the box. |
| `GEMINI_API_KEY` | Fallback if `API_KEY` unset | Standard Google GenAI SDK environment variable. |
| `GEMINI_STORE_NAME` | `flux-kb-store` | Display name (or full `fileSearchStores/...` resource name) of the target store. |
| `GEMINI_MODEL` | `gemini-3.5-flash` | Generative model used in `ask_bot.py` sanity checks. |
| `MAX_ARTICLES` | `40` | Target minimum/cap of published articles to fetch (must stay `>= 30`). |
| `DOCS_DIR` | `docs` | Local output directory for generated `<slug>.md` files. |
| `CHUNK_MAX_TOKENS` | `400` | `white_space_config.max_tokens_per_chunk` passed to Gemini File Search upload. |
| `CHUNK_OVERLAP_TOKENS` | `60` | `white_space_config.max_overlap_tokens` passed to Gemini File Search upload. |
| `GCS_LOG_BUCKET` | `""` (optional) | If set, uploads `last_run.log` summary artifact to this GCS bucket. |
| `GCS_LOG_OBJECT` | `last_run.log` | Object name inside `GCS_LOG_BUCKET` for public run-log inspection. |

---

## Hard Constraints & Take-Home Guardrails

1. **Repo & brand hygiene:** Never put `"optisigns"` in the GitHub repository name or Git remote (`flux-kb-agent` is compliant).
2. **No hardcoded secrets:** Never commit API keys, `.env`, or GCP service-account credentials. Load all secrets from environment variables / Secret Manager.
3. **Programmatic upload only:** All vector-store uploads and updates MUST happen via the Python `google-genai` API (`file_search_stores`), never manual UI drag-and-drop.
4. **Markdown fidelity:** Output `<slug>.md` files must preserve headings (`#`, `##`), fenced code blocks (` ``` `), and relative links, strip nav/ads/scripts, and include `Article URL: <html_url>` so Gemini can cite URLs accurately.
5. **Verbatim assistant system prompt (for AI Studio & `ask_bot.py`):**
   ```text
   You are OptiBot, the customer-support bot for OptiSigns.com.
   • Tone: helpful, factual, concise.
   • Only answer using the uploaded docs.
   • Max 5 bullet points; else link to the doc.
   • Cite up to 3 "Article URL:" lines per reply.
   ```
6. **Stateless delta sync:** `added`, `updated`, and `skipped` detection must rely on remote `custom_metadata` (`article_id`, `content_hash`) stored in the Gemini File Search Store so ephemeral containers (Cloud Run Jobs) never re-upload unchanged articles.
7. **Container contract:** `docker run --rm -e API_KEY=... <image>` must execute `python main.py` once, log `added`, `updated`, `skipped`, `files_embedded`, and `chunks_embedded`, and exit `0`.

---

## Failures and Ambiguity

- **Missing API key:** Fail fast in `src/config.py` with a clear message (`Set API_KEY or GEMINI_API_KEY`) and non-zero exit code.
- **Zendesk API rate limit / transient error:** Retry boundedly with backoff; fail loudly if fewer than 30 articles can be fetched when `MAX_ARTICLES >= 30`.
- **Gemini operation failure or timeout:** Surface the exact operation error and document name; do not mark an article as updated if its delete/upload failed.
- **GCS log upload error:** Log the error clearly with context (never swallow silently); decide whether a reporting failure should warn or fail based on strictness without corrupting vector-store state.
- **Ambiguity or scope changes:** Follow the change-control workflow in [`../INDEX.md`](../INDEX.md#change-control-workflow) and stop to ask before expanding scope or adding dependencies.

---

## Verification

Run from the repository root (`/home/thang/Documents/Courses/projects/flux-kb-agent`):

1. **Unit tests (mocked external APIs):**
   ```bash
   pytest -v
   ```
2. **Idempotent local pipeline check (requires `API_KEY` or `GEMINI_API_KEY` in `.env`):**
   ```bash
   python main.py   # Run 1: added >= 30, updated = 0, skipped = 0, exit 0
   python main.py   # Run 2: added = 0, updated = 0, skipped >= 30, exit 0
   ```
3. **Container contract check:**
   ```bash
   docker build -t flux-kb-agent .
   docker run --rm -e API_KEY="$GEMINI_API_KEY" flux-kb-agent
   ```
4. **Assistant sanity check:**
   ```bash
   python ask_bot.py "How do I add a YouTube video?"
   ```

## Related rules

- [Agent Skill Index](../INDEX.md) — change-control workflow and skill precedence.
- [Shared conventions](../shared/conventions.md) — commits, env vars, testing, error handling, dependency rules.
- [AI Services](../ai-services/ai-service.md) and [RAG rules](../ai-services/rules/01-rag.md).
- [DevOps](../devops/devops.md), [Testing](../testing/SKILL.md), and [Security](../security/SKILL.md).
