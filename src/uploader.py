"""Programmatic Google Gemini File Search Store uploader and delta sync client."""

from __future__ import annotations

import logging
import math
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from google import genai

from src.converter import ConvertedArticle
from src.delta import RemoteDoc, compute_delta

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SyncResult:
    """Summary counts produced after syncing articles to a File Search Store."""

    store_name: str
    added: int
    updated: int
    skipped: int
    files_embedded: int
    chunks_embedded: int


def estimate_chunks(markdown: str, max_tokens: int, overlap_tokens: int) -> int:
    """Estimate chunk count matching Gemini's white_space_config sliding window."""
    if max_tokens <= 0:
        raise ValueError(f"max_tokens must be > 0 (got {max_tokens}).")
    if overlap_tokens < 0 or overlap_tokens >= max_tokens:
        raise ValueError(
            f"overlap_tokens must satisfy 0 <= overlap < max_tokens (got {overlap_tokens}, {max_tokens})."
        )

    tokens = len(markdown.split())
    if tokens == 0:
        return 0
    if tokens <= max_tokens:
        return 1
    stride = max_tokens - overlap_tokens
    return 1 + math.ceil((tokens - max_tokens) / stride)


def get_or_create_store(client: genai.Client, store_name: str) -> str:
    """Resolve an existing Gemini File Search Store by resource name or display name, or create it."""
    if store_name.startswith("fileSearchStores/"):
        store = client.file_search_stores.get(name=store_name)
        if not store.name:
            raise RuntimeError(f"Store lookup returned empty name for {store_name!r}")
        return store.name

    for store in client.file_search_stores.list():
        if store.display_name == store_name and store.name:
            logger.info("Using existing File Search Store: %s (%s)", store.display_name, store.name)
            return store.name

    created = client.file_search_stores.create(config={"display_name": store_name})
    if not created.name:
        raise RuntimeError(f"Store creation returned empty name for {store_name!r}")
    logger.info("Created File Search Store: %s (%s)", created.display_name, created.name)
    return created.name


def _extract_metadata_map(custom_metadata: Any) -> dict[str, str]:
    """Convert a Gemini Document's custom_metadata entries into a key->string dict."""
    result: dict[str, str] = {}
    if not custom_metadata:
        return result

    for entry in custom_metadata:
        key = getattr(entry, "key", None)
        if not key:
            continue
        str_val = getattr(entry, "string_value", None)
        if str_val is not None:
            result[str(key)] = str(str_val)
            continue
        num_val = getattr(entry, "numeric_value", None)
        if num_val is not None:
            result[str(key)] = str(int(num_val)) if float(num_val).is_integer() else str(num_val)
    return result


def list_remote_docs(client: genai.Client, store_name: str) -> list[RemoteDoc]:
    """List all documents in a Gemini File Search Store and extract delta metadata."""
    docs: list[RemoteDoc] = []
    for doc in client.file_search_stores.documents.list(parent=store_name):
        meta = _extract_metadata_map(getattr(doc, "custom_metadata", None))
        raw_id = meta.get("article_id")
        if raw_id is None:
            logger.warning(
                "Skipping remote document %s: missing 'article_id' custom_metadata",
                getattr(doc, "name", "<unknown>"),
            )
            continue
        try:
            article_id = int(raw_id)
        except ValueError:
            logger.warning(
                "Skipping remote document %s: non-integer article_id=%r",
                getattr(doc, "name", "<unknown>"),
                raw_id,
            )
            continue

        doc_name = getattr(doc, "name", "") or ""
        if not doc_name:
            logger.warning("Skipping remote document with article_id=%s: missing name", article_id)
            continue

        docs.append(
            RemoteDoc(
                doc_name=doc_name,
                article_id=article_id,
                content_hash=meta.get("content_hash", ""),
                updated_at=meta.get("updated_at", ""),
            )
        )
    return docs


def _wait_for_operation(
    client: genai.Client,
    operation: Any,
    doc_label: str,
    poll_interval: float = 1.0,
    timeout_seconds: float = 180.0,
) -> None:
    """Poll a Gemini long-running upload operation until completion or failure."""
    deadline = time.monotonic() + timeout_seconds
    current = operation
    while not getattr(current, "done", False):
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Timed out waiting for Gemini upload operation on {doc_label}")
        time.sleep(poll_interval)
        current = client.operations.get(current)

    error = getattr(current, "error", None)
    if error:
        raise RuntimeError(f"Gemini upload operation failed for {doc_label}: {error}")


def _upload_article(
    client: genai.Client,
    store_name: str,
    article: ConvertedArticle,
    file_path: Path,
    chunk_max_tokens: int,
    chunk_overlap_tokens: int,
) -> None:
    """Upload one Markdown article file to Gemini File Search Store with metadata & chunking."""
    if not file_path.exists():
        raise FileNotFoundError(f"Expected Markdown file does not exist: {file_path}")

    operation = client.file_search_stores.upload_to_file_search_store(
        file=str(file_path),
        file_search_store_name=store_name,
        config={
            "mime_type": "text/markdown",
            "display_name": f"{article.slug}.md",
            "custom_metadata": [
                {"key": "article_id", "string_value": str(article.article_id)},
                {"key": "content_hash", "string_value": article.content_hash},
                {"key": "updated_at", "string_value": article.updated_at},
                {"key": "source_url", "string_value": article.html_url},
            ],
            "chunking_config": {
                "white_space_config": {
                    "max_tokens_per_chunk": chunk_max_tokens,
                    "max_overlap_tokens": chunk_overlap_tokens,
                }
            },
        },
    )
    _wait_for_operation(client, operation, f"{article.slug}.md")


def sync_to_store(
    client: genai.Client,
    store_name: str,
    articles: list[ConvertedArticle],
    docs_dir: Path,
    chunk_max_tokens: int = 400,
    chunk_overlap_tokens: int = 60,
) -> SyncResult:
    """Compute delta against Gemini File Search Store and upload only added/updated files."""
    resolved_store = get_or_create_store(client, store_name)
    remote_docs = list_remote_docs(client, resolved_store)
    plan = compute_delta(articles, remote_docs)

    logger.info(
        "Delta plan computed: to_add=%d, to_update=%d, skipped=%d",
        len(plan.to_add),
        len(plan.to_update),
        len(plan.skipped),
    )

    added = 0
    updated = 0
    files_embedded = 0
    chunks_embedded = 0

    for idx, article in enumerate(plan.to_add, start=1):
        file_path = docs_dir / f"{article.slug}.md"
        _upload_article(
            client=client,
            store_name=resolved_store,
            article=article,
            file_path=file_path,
            chunk_max_tokens=chunk_max_tokens,
            chunk_overlap_tokens=chunk_overlap_tokens,
        )
        added += 1
        files_embedded += 1
        chunks_embedded += estimate_chunks(article.markdown, chunk_max_tokens, chunk_overlap_tokens)
        logger.info("[add %d/%d] Embedded %s.md", idx, len(plan.to_add), article.slug)

    for idx, (article, stale_names) in enumerate(plan.to_update, start=1):
        for stale_name in stale_names:
            client.file_search_stores.documents.delete(
                name=stale_name,
                config={"force": True},
            )
            logger.info("[update %d/%d] Deleted stale doc %s", idx, len(plan.to_update), stale_name)

        file_path = docs_dir / f"{article.slug}.md"
        _upload_article(
            client=client,
            store_name=resolved_store,
            article=article,
            file_path=file_path,
            chunk_max_tokens=chunk_max_tokens,
            chunk_overlap_tokens=chunk_overlap_tokens,
        )
        updated += 1
        files_embedded += 1
        chunks_embedded += estimate_chunks(article.markdown, chunk_max_tokens, chunk_overlap_tokens)
        logger.info("[update %d/%d] Re-embedded %s.md", idx, len(plan.to_update), article.slug)

    return SyncResult(
        store_name=resolved_store,
        added=added,
        updated=updated,
        skipped=len(plan.skipped),
        files_embedded=files_embedded,
        chunks_embedded=chunks_embedded,
    )
