"""Fetch public HTML and PDF documents without bypassing access controls."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
from urllib.parse import urlparse

import requests


@dataclass
class FetchedDocument:
    url: str
    content: bytes
    content_type: str
    source_type: str
    local_path: Path | None = None
    error: str | None = None


def read_urls(path: str | Path) -> list[str]:
    """Read manually supplied URLs, ignoring comments and blank lines."""
    urls: list[str] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            urls.append(stripped)
    return urls


def infer_source_type(url: str, content_type: str) -> str:
    lower_url = urlparse(url).path.lower()
    lower_type = content_type.lower()
    if lower_url.endswith(".pdf") or "application/pdf" in lower_type:
        return "pdf"
    return "html"


def fetch_url(url: str, timeout: int = 25, user_agent: str | None = None) -> FetchedDocument:
    """Fetch a public URL using normal HTTP requests only."""
    headers = {"User-Agent": user_agent or "trademark-case-finder/0.1"}
    try:
        response = requests.get(url, headers=headers, timeout=timeout, allow_redirects=True)
        response.raise_for_status()
    except requests.RequestException as exc:
        return FetchedDocument(url=url, content=b"", content_type="", source_type="unknown", error=str(exc))

    content_type = response.headers.get("content-type", "")
    source_type = infer_source_type(response.url, content_type)
    return FetchedDocument(
        url=response.url,
        content=response.content,
        content_type=content_type,
        source_type=source_type,
    )


def fetch_urls(urls: Iterable[str], timeout: int = 25, user_agent: str | None = None) -> list[FetchedDocument]:
    return [fetch_url(url, timeout=timeout, user_agent=user_agent) for url in urls]
