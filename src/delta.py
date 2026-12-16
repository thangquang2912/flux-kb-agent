"""Stateless delta computation comparing local Markdown articles to remote store docs."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from src.converter import ConvertedArticle


@dataclass(frozen=True)
class RemoteDoc:
    """Metadata representation of a document currently stored in Gemini File Search."""

    doc_name: str
    article_id: int
    content_hash: str
    updated_at: str = ""


@dataclass(frozen=True)
class DeltaPlan:
    """Partition of scraped articles into add, update (with stale doc names), and skip."""

    to_add: list[ConvertedArticle]
    to_update: list[tuple[ConvertedArticle, list[str]]]
    skipped: list[ConvertedArticle]


def compute_delta(
    articles: list[ConvertedArticle],
    remote_docs: list[RemoteDoc],
) -> DeltaPlan:
    """Classify articles into added, updated (replacing stale docs), or skipped."""
    remote_by_id: dict[int, list[RemoteDoc]] = defaultdict(list)
    for doc in remote_docs:
        remote_by_id[doc.article_id].append(doc)

    to_add: list[ConvertedArticle] = []
    to_update: list[tuple[ConvertedArticle, list[str]]] = []
    skipped: list[ConvertedArticle] = []

    for article in articles:
        existing = remote_by_id.get(article.article_id)
        if not existing:
            to_add.append(article)
            continue

        if len(existing) == 1 and existing[0].content_hash == article.content_hash:
            skipped.append(article)
            continue

        stale_names = [doc.doc_name for doc in existing]
        to_update.append((article, stale_names))

    return DeltaPlan(to_add=to_add, to_update=to_update, skipped=skipped)
