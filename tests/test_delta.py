"""Unit tests for stateless delta classification logic."""

from __future__ import annotations

from src.converter import ConvertedArticle
from src.delta import RemoteDoc, compute_delta


def _make_article(article_id: int, content_hash: str) -> ConvertedArticle:
    return ConvertedArticle(
        article_id=article_id,
        slug=f"{article_id}-sample",
        title=f"Sample {article_id}",
        html_url=f"https://support.optisigns.com/hc/en-us/articles/{article_id}-Sample",
        updated_at="2026-12-10T00:00:00Z",
        markdown=f"# Sample {article_id}\n",
        content_hash=content_hash,
    )


def test_should_classify_new_articles_into_to_add() -> None:
    articles = [_make_article(101, "hash-a"), _make_article(102, "hash-b")]

    plan = compute_delta(articles, remote_docs=[])

    assert [a.article_id for a in plan.to_add] == [101, 102]
    assert plan.to_update == []
    assert plan.skipped == []


def test_should_skip_articles_with_single_matching_remote_hash() -> None:
    article = _make_article(101, "hash-same")
    remote = [RemoteDoc(doc_name="stores/1/documents/d1", article_id=101, content_hash="hash-same")]

    plan = compute_delta([article], remote)

    assert plan.to_add == []
    assert plan.to_update == []
    assert [a.article_id for a in plan.skipped] == [101]


def test_should_mark_changed_hash_for_update_with_stale_doc_name() -> None:
    article = _make_article(101, "hash-new")
    remote = [RemoteDoc(doc_name="stores/1/documents/old-1", article_id=101, content_hash="hash-old")]

    plan = compute_delta([article], remote)

    assert plan.to_add == []
    assert plan.skipped == []
    assert plan.to_update == [(article, ["stores/1/documents/old-1"])]


def test_should_deduplicate_multiple_remote_docs_via_to_update() -> None:
    article = _make_article(101, "hash-same")
    remote = [
        RemoteDoc(doc_name="stores/1/documents/dup-1", article_id=101, content_hash="hash-same"),
        RemoteDoc(doc_name="stores/1/documents/dup-2", article_id=101, content_hash="hash-same"),
    ]

    plan = compute_delta([article], remote)

    assert plan.to_add == []
    assert plan.skipped == []
    assert plan.to_update == [
        (article, ["stores/1/documents/dup-1", "stores/1/documents/dup-2"])
    ]


def test_should_partition_mixed_add_update_and_skip_batches() -> None:
    a_add = _make_article(1, "h1")
    a_update = _make_article(2, "h2-new")
    a_skip = _make_article(3, "h3")

    remote = [
        RemoteDoc(doc_name="stores/1/documents/d2", article_id=2, content_hash="h2-old"),
        RemoteDoc(doc_name="stores/1/documents/d3", article_id=3, content_hash="h3"),
    ]

    plan = compute_delta([a_add, a_update, a_skip], remote)

    assert plan.to_add == [a_add]
    assert plan.to_update == [(a_update, ["stores/1/documents/d2"])]
    assert plan.skipped == [a_skip]
