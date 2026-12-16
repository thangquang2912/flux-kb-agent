"""Unit tests for HTML-to-Markdown conversion, slug generation, and hashing."""

from __future__ import annotations

from pathlib import Path

from src.converter import convert_article, html_to_markdown, save_articles, slugify
from src.scraper import RawArticle


def test_should_preserve_atx_headings_fenced_code_lists_and_links() -> None:
    html = """
    <h2>Getting Started</h2>
    <p>See <a href="/hc/en-us/articles/123">the guide</a> or jump to <a href="#steps">steps</a>.</p>
    <h3 id="steps">Steps</h3>
    <ul><li>First item</li><li>Second item</li></ul>
    <pre><code class="language-json">{"ok": true}</code></pre>
    <pre>plain command</pre>
    """

    md = html_to_markdown(html)

    assert "## Getting Started" in md
    assert "### Steps" in md
    assert "[the guide](/hc/en-us/articles/123)" in md
    assert "[steps](#steps)" in md
    assert "- First item" in md
    assert "- Second item" in md
    assert "```json\n{\"ok\": true}\n```" in md
    assert "```\nplain command\n```" in md


def test_should_strip_noisy_html_tags_and_unwrap_spans() -> None:
    html = """
    <nav><a href="/home">Home Nav</a></nav>
    <script>alert("xss")</script>
    <style>.hidden { display: none; }</style>
    <noscript>Enable JS</noscript>
    <iframe src="https://ads.example.com/ad"></iframe>
    <aside>Related Promo</aside>
    <form><button>Subscribe</button></form>
    <h3><span style="color: #434343;">Clean Heading</span></h3>
    <p><span style="font-weight: 400;">Body content stays.</span></p>
    <footer>Copyright footer</footer>
    """

    md = html_to_markdown(html)

    assert "### Clean Heading" in md
    assert "Body content stays." in md
    for forbidden in ("Home Nav", "alert", ".hidden", "Enable JS", "Related Promo", "Subscribe", "Copyright footer", "<span"):
        assert forbidden not in md


def test_should_prepend_title_article_url_and_updated_at_header() -> None:
    raw = RawArticle(
        article_id=360051014713,
        title="How to Use YouTube with OptiSigns",
        html_url="https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns",
        body_html="<p>Paste your YouTube link.</p>",
        updated_at="2026-11-25T18:07:32Z",
    )

    converted = convert_article(raw)

    lines = converted.markdown.splitlines()
    assert lines[0] == "# How to Use YouTube with OptiSigns"
    assert lines[2] == (
        "Article URL: https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns"
    )
    assert lines[3] == "Updated At: 2026-11-25T18:07:32Z"
    assert "Paste your YouTube link." in converted.markdown


def test_should_extract_slug_from_url_and_fallback_to_id_and_title() -> None:
    url_slug = slugify(
        "https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns",
        "Ignored Title",
        360051014713,
    )
    fallback_slug = slugify("https://support.optisigns.com/", "Hello, World! (v2)", 999)

    assert url_slug == "360051014713-how-to-use-youtube-with-optisigns"
    assert fallback_slug == "999-hello-world-v2"


def test_should_produce_deterministic_sha256_and_save_markdown_files(tmp_path: Path) -> None:
    raw = RawArticle(
        article_id=42,
        title="Webhook Setup",
        html_url="https://support.optisigns.com/hc/en-us/articles/42-Webhook-Setup",
        body_html="<p>Send POST requests.</p>",
        updated_at="2026-12-01T00:00:00Z",
    )

    first = convert_article(raw)
    second = convert_article(raw)
    assert first.content_hash == second.content_hash
    assert len(first.content_hash) == 64

    written = save_articles([first], tmp_path)
    assert written == [tmp_path / "42-webhook-setup.md"]
    assert written[0].read_text(encoding="utf-8") == first.markdown
