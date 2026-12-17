# flux-kb-agent

Stateless knowledge-base sync agent that scrapes >= 30 Help Center articles via the Zendesk API, normalizes them into clean Markdown, and performs incremental delta uploads into a **Google Gemini File Search Store** via API — deployed as a daily **GCP Cloud Run Job**.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.sample .env   # set API_KEY=<your_gemini_api_key>
```

## Run Locally & Docker

```bash
# 1. Scrape, normalize to docs/<slug>.md, and delta-sync to Gemini File Search Store
python main.py

# 2. Query the assistant with the verbatim system prompt (prompts/system.txt)
python ask_bot.py "How do I add a YouTube video?"

# 3. Run unit tests
pytest -v

# 4. Run containerized job once (exits 0)
docker build -t flux-kb-agent .
docker run --rm -e API_KEY="$API_KEY" flux-kb-agent
```

## Chunking & Delta Strategy

- **Markdown normalization (`src/converter.py`):** Strips `<script>`, `<style>`, `<nav>`, `<iframe>`, `<footer>`, and inline `<span>` noise; preserves ATX headings, fenced code blocks, and links; prepends `# <Title>`, `Article URL:`, and `Updated At:` so Gemini can cite URLs accurately.
- **Chunking (`src/uploader.py`):** Uses Gemini `white_space_config` with `max_tokens_per_chunk=400` and `max_overlap_tokens=60` (~15% overlap keeps multi-step instructions intact across chunk boundaries) and logs both `files_embedded` and `chunks_embedded`.
- **Stateless delta sync (`src/delta.py`):** Stores `article_id` (`string_value` to preserve 14-digit precision) and SHA-256 `content_hash` in remote `custom_metadata`. Re-runs upload only `added` and `updated` articles (deleting stale docs with `force=True`) and report `added`, `updated`, and `skipped` counts without any local state or external database.

## Daily Job Deployment & Public Logs

Deployed to **GCP Cloud Run Jobs** (`asia-southeast1`) via [`deploy/gcp-deploy.sh`](deploy/gcp-deploy.sh), using Secret Manager (`flux-kb-gemini-api-key`) and a daily **Cloud Scheduler** trigger (`0 2 * * * UTC`):

- **Public last-run log artifact:** https://storage.googleapis.com/flux-kb-logs-project-fd4a1a48/last_run.log

## Sanity Check Screenshot

![OptiBot sanity check](assets/sanity_check.png)
