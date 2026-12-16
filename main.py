"""End-to-end knowledge-base scrape, Markdown conversion, and Gemini delta sync entrypoint."""

from __future__ import annotations

import logging
import sys

from google import genai

from src.config import load_config
from src.converter import convert_article, save_articles
from src.reporter import report_run
from src.scraper import fetch_articles
from src.uploader import SyncResult, sync_to_store

logger = logging.getLogger(__name__)


def run_pipeline() -> SyncResult:
    """Execute one full scrape -> convert -> delta sync -> report cycle."""
    config = load_config()
    api_key = config.require_api_key()

    logger.info("Fetching up to %d articles from Zendesk Help Center...", config.max_articles)
    raw_articles = fetch_articles(max_articles=config.max_articles)
    converted = [convert_article(raw) for raw in raw_articles]
    save_articles(converted, config.docs_dir)
    logger.info("Saved %d Markdown files to %s/", len(converted), config.docs_dir)

    client = genai.Client(api_key=api_key)
    result = sync_to_store(
        client=client,
        store_name=config.gemini_store_name,
        articles=converted,
        docs_dir=config.docs_dir,
        chunk_max_tokens=config.chunk_max_tokens,
        chunk_overlap_tokens=config.chunk_overlap_tokens,
    )
    report_run(
        result=result,
        total_scraped=len(converted),
        gcs_bucket=config.gcs_log_bucket,
        gcs_object=config.gcs_log_object,
    )
    return result


def main() -> int:
    """CLI / container entrypoint returning 0 on success and 1 on fatal errors."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    try:
        run_pipeline()
    except Exception:
        logger.exception("flux-kb-agent pipeline failed")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
