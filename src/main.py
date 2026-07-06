"""Command-line entry point for trademark-case-finder."""
from __future__ import annotations

import argparse
from dataclasses import asdict
from pathlib import Path

import yaml

from export_excel import export_results
from extract_evidence import extract_evidence
from fetch_docs import fetch_urls, read_urls
from parse_html import parse_html
from parse_pdf import parse_pdf
from score_cases import score_case


def load_yaml(path: str | Path) -> dict:
    with Path(path).open("r", encoding="utf-8") as file:
        return yaml.safe_load(file) or {}


def parse_document(document) -> tuple[str, str]:
    if document.source_type == "pdf":
        return parse_pdf(document.content)
    return parse_html(document.content, document.url)


def build_row(document, title: str, text: str, groups: dict[str, list[str]], reliable_domains: list[str]) -> dict:
    evidence = extract_evidence(title, text, groups)
    row = asdict(evidence)
    row.pop("keyword_hits", None)
    row["url"] = document.url
    row["source_type"] = document.source_type
    row["score"] = score_case(text, row, document.url, reliable_domains)
    row["notes"] = document.error or ""
    return row


def main() -> int:
    parser = argparse.ArgumentParser(description="Find trademark infringement cases with valuation reports and damage calculations.")
    parser.add_argument("--urls", default="input/urls.txt", help="Path to a newline-delimited URL list.")
    parser.add_argument("--queries", default="config/queries.yml", help="Keyword configuration file.")
    parser.add_argument("--sources", default="config/sources.yml", help="Source reliability configuration file.")
    parser.add_argument("--output", default="output", help="Output directory for CSV and Excel files.")
    args = parser.parse_args()

    query_config = load_yaml(args.queries)
    source_config = load_yaml(args.sources)
    groups = query_config.get("keyword_groups", {})
    reliable_domains = source_config.get("reliable_domains", [])
    request_config = source_config.get("request", {})

    urls = read_urls(args.urls)
    rows: list[dict] = []
    for document in fetch_urls(
        urls,
        timeout=int(request_config.get("timeout_seconds", 25)),
        user_agent=request_config.get("user_agent"),
    ):
        if document.error:
            rows.append({"url": document.url, "source_type": document.source_type, "score": 0, "notes": document.error})
            continue
        title, text = parse_document(document)
        rows.append(build_row(document, title, text, groups, reliable_domains))

    csv_path, excel_path = export_results(rows, args.output)
    print(f"Exported {len(rows)} rows to {csv_path} and {excel_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
