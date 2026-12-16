"""HTML-to-Markdown normalizer and SHA-256 content hasher."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

from bs4 import BeautifulSoup
from markdownify import MarkdownConverter

from src.config import load_config
from src.scraper import RawArticle, fetch_articles

NOISY_TAGS = ("script", "style", "noscript", "nav", "footer", "aside", "iframe", "form", "button")
_SLUG_INVALID_RE = re.compile(r"[^a-z0-9]+")
_MULTI_HYPHEN_RE = re.compile(r"-{2,}")
_MULTI_BLANK_LINES_RE = re.compile(r"\n{3,}")


@dataclass(frozen=True)
class ConvertedArticle:
    """Normalized Markdown article ready for local storage and delta sync."""

    article_id: int
    slug: str
    title: str
    html_url: str
    updated_at: str
    markdown: str
    content_hash: str


class _CleanMarkdownConverter(MarkdownConverter):
    """Markdownify converter configured for ATX headings, fenced code, and clean links."""

    def convert_pre(self, el, text, parent_tags=None):  # type: ignore[override]
        code_el = el.find("code")
        language = ""
        if code_el is not None:
            for cls in code_el.get("class") or []:
                if isinstance(cls, str) and cls.startswith("language-"):
                    language = cls.removeprefix("language-").strip()
                    break
            raw_code = code_el.get_text()
        else:
            raw_code = el.get_text()

        cleaned = raw_code.strip("\n")
        if not cleaned:
            return ""
        return f"\n\n```{language}\n{cleaned}\n```\n\n"


def _sanitize_slug(text: str) -> str:
    lowered = text.strip().lower()
    replaced = _SLUG_INVALID_RE.sub("-", lowered)
    collapsed = _MULTI_HYPHEN_RE.sub("-", replaced).strip("-")
    return collapsed


def slugify(html_url: str, title: str, article_id: int) -> str:
    """Build a safe filesystem slug from the article URL path, falling back to id + title."""
    path = urlparse(html_url).path.rstrip("/")
    last_segment = path.rsplit("/", maxsplit=1)[-1] if path else ""
    candidate = _sanitize_slug(last_segment)
    if candidate:
        return candidate

    title_slug = _sanitize_slug(title)
    return f"{article_id}-{title_slug}" if title_slug else str(article_id)


def html_to_markdown(html: str) -> str:
    """Strip noisy HTML elements and convert body HTML to normalized ATX Markdown."""
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup.find_all(NOISY_TAGS):
        tag.decompose()

    for span in soup.find_all("span"):
        span.unwrap()

    converter = _CleanMarkdownConverter(
        heading_style="ATX",
        bullets="-",
        escape_asterisks=False,
        escape_underscores=False,
    )
    raw_md = converter.convert_soup(soup)

    lines = [line.rstrip() for line in raw_md.splitlines()]
    normalized = "\n".join(lines)
    normalized = _MULTI_BLANK_LINES_RE.sub("\n\n", normalized).strip()
    return f"{normalized}\n" if normalized else ""


def convert_article(raw: RawArticle) -> ConvertedArticle:
    """Normalize a RawArticle into Markdown with metadata header and deterministic SHA-256."""
    title = raw.title.strip() or f"Article {raw.article_id}"
    body_md = html_to_markdown(raw.body_html).strip()

    sections = [
        f"# {title}",
        f"Article URL: {raw.html_url}\nUpdated At: {raw.updated_at}",
    ]
    if body_md:
        sections.append(body_md)

    markdown = "\n\n".join(sections).rstrip() + "\n"
    content_hash = hashlib.sha256(markdown.encode("utf-8")).hexdigest()

    return ConvertedArticle(
        article_id=raw.article_id,
        slug=slugify(raw.html_url, title, raw.article_id),
        title=title,
        html_url=raw.html_url,
        updated_at=raw.updated_at,
        markdown=markdown,
        content_hash=content_hash,
    )


def save_articles(articles: list[ConvertedArticle], docs_dir: Path) -> list[Path]:
    """Write converted `<slug>.md` files to `docs_dir` and return their paths."""
    docs_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for article in articles:
        out_path = docs_dir / f"{article.slug}.md"
        out_path.write_text(article.markdown, encoding="utf-8")
        written.append(out_path)
    return written


def _run_phase2_cli() -> None:
    config = load_config()
    raw_articles = fetch_articles(max_articles=config.max_articles)
    converted = [convert_article(item) for item in raw_articles]
    paths = save_articles(converted, config.docs_dir)
    print(f"Fetched {len(raw_articles)} articles -> wrote {len(paths)} Markdown files to {config.docs_dir}/")


if __name__ == "__main__":
    _run_phase2_cli()
