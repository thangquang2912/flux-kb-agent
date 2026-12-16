"""Structured run-summary reporting and optional GCS artifact logging."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from src.uploader import SyncResult

logger = logging.getLogger(__name__)


def format_run_summary(
    result: SyncResult,
    total_scraped: int,
    timestamp_utc: str | None = None,
) -> str:
    """Render a deterministic plain-text summary for stdout logs and GCS run artifacts."""
    ts = timestamp_utc or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = [
        "=== flux-kb-agent sync summary ===",
        f"timestamp_utc: {ts}",
        f"store_name: {result.store_name}",
        f"total_scraped: {total_scraped}",
        f"added: {result.added}",
        f"updated: {result.updated}",
        f"skipped: {result.skipped}",
        f"files_embedded: {result.files_embedded}",
        f"chunks_embedded: {result.chunks_embedded}",
    ]
    return "\n".join(lines) + "\n"


def report_run(
    result: SyncResult,
    total_scraped: int,
    gcs_bucket: str = "",
    gcs_object: str = "last_run.log",
) -> str:
    """Log run counts and optionally publish the summary artifact to Google Cloud Storage."""
    summary = format_run_summary(result=result, total_scraped=total_scraped)
    print(summary, end="", flush=True)

    bucket_name = gcs_bucket.strip()
    if bucket_name:
        object_name = gcs_object.strip() or "last_run.log"
        from google.cloud import storage

        storage_client = storage.Client()
        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(object_name)
        blob.upload_from_string(summary, content_type="text/plain; charset=utf-8")
        public_url = f"https://storage.googleapis.com/{bucket_name}/{object_name}"
        logger.info("Uploaded run log artifact to gs://%s/%s (%s)", bucket_name, object_name, public_url)

    return summary
