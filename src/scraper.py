"""Zendesk Help Center API scraper for published support articles."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse

import requests

logger = logging.getLogger(__name__)

ZENDESK_HOST = "support.optisigns.com"
ZENDESK_ARTICLES_URL = (
    f"https://{ZENDESK_HOST}/api/v2/help_center/en-us/articles.json"
)
ZENDESK_ARTICLE_DETAIL_URL = (
    f"https://{ZENDESK_HOST}/api/v2/help_center/en-us/articles/{{article_id}}.json"
)
DEFAULT_REQUIRED_ARTICLE_IDS: tuple[int, ...] = (360051014713,)
MIN_REQUIRED_ARTICLES = 30
REQUEST_TIMEOUT_SECONDS = 15
MAX_RETRIES = 3


@dataclass(frozen=True)
class RawArticle:
    """Raw article payload fetched from the Zendesk Help Center API."""

    article_id: int
    title: str
    html_url: str
    body_html: str
    updated_at: str


def _validate_zendesk_url(url: str) -> None:
    """Reject unexpected schemes or hosts before performing outbound HTTP."""
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.netloc != ZENDESK_HOST:
        raise ValueError(f"Refusing outbound request to untrusted URL: {url!r}")


def _get_json_with_retry(
    session: requests.Session,
    url: str,
    timeout: int = REQUEST_TIMEOUT_SECONDS,
    max_retries: int = MAX_RETRIES,
) -> dict[str, Any]:
    """Fetch JSON from Zendesk with bounded exponential backoff on 429/5xx errors."""
    _validate_zendesk_url(url)

    last_error: Exception | None = None
    for attempt in range(max_retries):
        try:
            response = session.get(url, timeout=timeout)
            if response.status_code == 429 or 500 <= response.status_code < 600:
                retry_after_raw = response.headers.get("Retry-After")
                if retry_after_raw and retry_after_raw.isdigit():
                    delay = min(float(retry_after_raw), 10.0)
                else:
                    delay = float(2**attempt)
                last_error = requests.HTTPError(
                    f"HTTP {response.status_code} from {url}", response=response
                )
                if attempt < max_retries - 1:
                    logger.warning(
                        "Transient HTTP %s from %s; retrying in %.1fs (%d/%d)",
                        response.status_code,
                        url,
                        delay,
                        attempt + 1,
                        max_retries,
                    )
                    time.sleep(delay)
                    continue
                raise last_error

            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                raise ValueError(f"Expected JSON object from {url}, got {type(payload).__name__}")
            return payload
        except requests.RequestException as exc:
            last_error = exc
            if attempt < max_retries - 1:
                delay = float(2**attempt)
                logger.warning(
                    "Request error for %s (%s); retrying in %.1fs (%d/%d)",
                    url,
                    exc,
                    delay,
                    attempt + 1,
                    max_retries,
                )
                time.sleep(delay)
                continue
            raise

    assert last_error is not None
    raise last_error


def _parse_article(item: dict[str, Any]) -> RawArticle | None:
    """Convert a Zendesk JSON article dict to RawArticle if published and non-empty."""
    if item.get("draft", False):
        return None

    body = item.get("body")
    if not isinstance(body, str) or not body.strip():
        return None

    article_id = item.get("id")
    title = item.get("title")
    html_url = item.get("html_url")
    updated_at = item.get("updated_at")

    if not isinstance(article_id, int) or not isinstance(title, str) or not isinstance(html_url, str):
        return None

    return RawArticle(
        article_id=article_id,
        title=title.strip(),
        html_url=html_url.strip(),
        body_html=body,
        updated_at=str(updated_at or "").strip(),
    )


def fetch_articles(
    max_articles: int = 40,
    required_article_ids: tuple[int, ...] = DEFAULT_REQUIRED_ARTICLE_IDS,
    session: requests.Session | None = None,
) -> list[RawArticle]:
    """Fetch up to `max_articles` published articles, ensuring `required_article_ids` are included."""
    if max_articles < 1:
        raise ValueError(f"max_articles must be >= 1 (got {max_articles}).")

    own_session = session is None
    active_session = session or requests.Session()
    active_session.headers.setdefault("User-Agent", "flux-kb-agent/1.0")

    try:
        articles: list[RawArticle] = []
        seen_ids: set[int] = set()
        next_url: str | None = f"{ZENDESK_ARTICLES_URL}?per_page=100"

        while next_url and len(articles) < max_articles:
            payload = _get_json_with_retry(active_session, next_url)
            for item in payload.get("articles", []):
                if not isinstance(item, dict):
                    continue
                parsed = _parse_article(item)
                if parsed is None or parsed.article_id in seen_ids:
                    continue
                seen_ids.add(parsed.article_id)
                articles.append(parsed)
                if len(articles) >= max_articles:
                    break

            raw_next = payload.get("next_page")
            next_url = raw_next if isinstance(raw_next, str) and raw_next.strip() else None

        required_set = set(required_article_ids)
        for req_id in required_article_ids:
            if req_id in seen_ids:
                continue
            detail_url = ZENDESK_ARTICLE_DETAIL_URL.format(article_id=req_id)
            detail_payload = _get_json_with_retry(active_session, detail_url)
            article_dict = detail_payload.get("article")
            if not isinstance(article_dict, dict):
                raise RuntimeError(f"Missing 'article' payload for required ID {req_id}")
            req_article = _parse_article(article_dict)
            if req_article is None:
                raise RuntimeError(f"Required article {req_id} is draft or has an empty body")

            seen_ids.add(req_article.article_id)
            if len(articles) >= max_articles:
                # Replace the last non-required article so total respects max_articles.
                replace_idx = next(
                    (
                        idx
                        for idx in range(len(articles) - 1, -1, -1)
                        if articles[idx].article_id not in required_set
                    ),
                    None,
                )
                if replace_idx is not None:
                    articles[replace_idx] = req_article
                else:
                    articles.append(req_article)
            else:
                articles.append(req_article)

        if max_articles >= MIN_REQUIRED_ARTICLES and len(articles) < MIN_REQUIRED_ARTICLES:
            raise RuntimeError(
                f"Expected at least {MIN_REQUIRED_ARTICLES} published articles, "
                f"but fetched only {len(articles)}."
            )

        return articles
    finally:
        if own_session:
            active_session.close()
