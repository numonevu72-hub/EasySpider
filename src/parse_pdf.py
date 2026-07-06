"""PDF parsing helpers."""
from __future__ import annotations

from io import BytesIO

import pdfplumber
from pypdf import PdfReader


def parse_pdf(content: bytes) -> tuple[str, str]:
    """Return metadata title and extracted text from PDF bytes."""
    title = ""
    parts: list[str] = []
    bio = BytesIO(content)
    try:
        with pdfplumber.open(bio) as pdf:
            for page in pdf.pages:
                text = page.extract_text() or ""
                if text:
                    parts.append(text)
    except Exception:
        parts = []

    if not parts:
        bio.seek(0)
        reader = PdfReader(bio)
        metadata = reader.metadata
        title = str(metadata.title or "") if metadata else ""
        parts = [page.extract_text() or "" for page in reader.pages]
    return title, "\n".join(part for part in parts if part)
