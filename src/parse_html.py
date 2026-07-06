"""HTML parsing helpers."""
from __future__ import annotations

from bs4 import BeautifulSoup
import trafilatura


def parse_html(content: bytes, url: str | None = None) -> tuple[str, str]:
    """Return title and readable text from HTML bytes."""
    html = content.decode("utf-8", errors="ignore")
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    extracted = trafilatura.extract(html, url=url, include_comments=False, include_tables=True)
    if extracted:
        return title, extracted
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return title, soup.get_text("\n", strip=True)
