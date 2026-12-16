"""Unit tests for Gemini File Search Store uploader with mocked SDK client."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from src.converter import ConvertedArticle
from src.uploader import (
    estimate_chunks,
    get_or_create_store,
    list_remote_docs,
    sync_to_store,
)


def _meta_entry(key: str, *, string_value: str | None = None, numeric_value: float | None = None):
    return SimpleNamespace(key=key, string_value=string_value, numeric_value=numeric_value)


def _make_article(article_id: int, slug: str, word_count: int, content_hash: str) -> ConvertedArticle:
    markdown = " ".join(["word"] * word_count)
    return ConvertedArticle(
        article_id=article_id,
        slug=slug,
        title=f"Title {article_id}",
        html_url=f"https://support.optisigns.com/hc/en-us/articles/{article_id}-{slug}",
        updated_at="2026-12-16T00:00:00Z",
        markdown=markdown,
        content_hash=content_hash,
    )


def test_should_estimate_chunks_across_boundary_and_overlap_cases() -> None:
    assert estimate_chunks("", 400, 60) == 0
    assert estimate_chunks("one two three", 400, 60) == 1
    assert estimate_chunks(" ".join(["w"] * 400), 400, 60) == 1
    assert estimate_chunks(" ".join(["w"] * 401), 400, 60) == 2
    assert estimate_chunks(" ".join(["w"] * 740), 400, 60) == 2
    assert estimate_chunks(" ".join(["w"] * 741), 400, 60) == 3

    with pytest.raises(ValueError):
        estimate_chunks("abc", 0, 0)
    with pytest.raises(ValueError):
        estimate_chunks("abc", 100, 100)


def test_should_get_or_create_store_by_resource_name_display_name_or_new() -> None:
    client = MagicMock()
    client.file_search_stores.get.return_value = SimpleNamespace(name="fileSearchStores/direct-1")
    assert get_or_create_store(client, "fileSearchStores/direct-1") == "fileSearchStores/direct-1"

    client.file_search_stores.list.return_value = [
        SimpleNamespace(name="fileSearchStores/other", display_name="other-store"),
        SimpleNamespace(name="fileSearchStores/target", display_name="flux-kb-store"),
    ]
    assert get_or_create_store(client, "flux-kb-store") == "fileSearchStores/target"
    client.file_search_stores.create.assert_not_called()

    client.file_search_stores.list.return_value = []
    client.file_search_stores.create.return_value = SimpleNamespace(
        name="fileSearchStores/created-1",
        display_name="flux-kb-store",
    )
    assert get_or_create_store(client, "flux-kb-store") == "fileSearchStores/created-1"


def test_should_list_remote_docs_preserving_14_digit_string_id_and_skipping_missing_id() -> None:
    client = MagicMock()
    client.file_search_stores.documents.list.return_value = [
        SimpleNamespace(
            name="fileSearchStores/s1/documents/d1",
            custom_metadata=[
                _meta_entry("article_id", string_value="58353855836307"),
                _meta_entry("content_hash", string_value="abc123"),
                _meta_entry("updated_at", string_value="2026-12-11T18:06:45Z"),
            ],
        ),
        SimpleNamespace(
            name="fileSearchStores/s1/documents/d2",
            custom_metadata=[
                _meta_entry("article_id", numeric_value=42.0),
                _meta_entry("content_hash", string_value="def456"),
            ],
        ),
        SimpleNamespace(
            name="fileSearchStores/s1/documents/missing-id",
            custom_metadata=[_meta_entry("content_hash", string_value="orphan")],
        ),
    ]

    docs = list_remote_docs(client, "fileSearchStores/s1")

    assert len(docs) == 2
    assert docs[0].article_id == 58353855836307
    assert docs[0].content_hash == "abc123"
    assert docs[1].article_id == 42
    assert docs[1].content_hash == "def456"


def test_should_sync_add_update_and_skip_with_force_delete_and_chunk_counts(tmp_path: Path) -> None:
    a_add = _make_article(1001, "1001-new", word_count=50, content_hash="h1-new")
    a_update = _make_article(1002, "1002-upd", word_count=450, content_hash="h2-new")
    a_skip = _make_article(1003, "1003-same", word_count=100, content_hash="h3-same")

    for article in (a_add, a_update, a_skip):
        (tmp_path / f"{article.slug}.md").write_text(article.markdown, encoding="utf-8")

    client = MagicMock()
    client.file_search_stores.list.return_value = [
        SimpleNamespace(name="fileSearchStores/s1", display_name="flux-kb-store")
    ]
    client.file_search_stores.documents.list.return_value = [
        SimpleNamespace(
            name="fileSearchStores/s1/documents/stale-1002",
            custom_metadata=[
                _meta_entry("article_id", string_value="1002"),
                _meta_entry("content_hash", string_value="h2-old"),
            ],
        ),
        SimpleNamespace(
            name="fileSearchStores/s1/documents/same-1003",
            custom_metadata=[
                _meta_entry("article_id", string_value="1003"),
                _meta_entry("content_hash", string_value="h3-same"),
            ],
        ),
    ]
    client.file_search_stores.upload_to_file_search_store.return_value = SimpleNamespace(
        done=True,
        error=None,
    )

    result = sync_to_store(
        client=client,
        store_name="flux-kb-store",
        articles=[a_add, a_update, a_skip],
        docs_dir=tmp_path,
        chunk_max_tokens=400,
        chunk_overlap_tokens=60,
    )

    assert result.store_name == "fileSearchStores/s1"
    assert result.added == 1
    assert result.updated == 1
    assert result.skipped == 1
    assert result.files_embedded == 2
    assert result.chunks_embedded == 3  # 1 chunk for 50 words + 2 chunks for 450 words

    client.file_search_stores.documents.delete.assert_called_once_with(
        name="fileSearchStores/s1/documents/stale-1002",
        config={"force": True},
    )
    assert client.file_search_stores.upload_to_file_search_store.call_count == 2

    first_upload_kwargs = client.file_search_stores.upload_to_file_search_store.call_args_list[0].kwargs
    assert first_upload_kwargs["config"]["mime_type"] == "text/markdown"
    assert first_upload_kwargs["config"]["chunking_config"] == {
        "white_space_config": {"max_tokens_per_chunk": 400, "max_overlap_tokens": 60}
    }
    meta_by_key = {m["key"]: m["string_value"] for m in first_upload_kwargs["config"]["custom_metadata"]}
    assert meta_by_key["article_id"] == "1001"
    assert meta_by_key["content_hash"] == "h1-new"
