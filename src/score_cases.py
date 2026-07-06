"""Relevance scoring for trademark infringement valuation cases."""
from __future__ import annotations

from urllib.parse import urlparse

PENALTY_TRANSACTION_TERMS = ["商标转让", "出资", "并购", "重组", "质押"]
LITIGATION_CONTEXT_TERMS = ["侵权", "赔偿", "纠纷"]


def source_reliability_score(url: str, reliable_domains: list[str] | None = None) -> int:
    reliable_domains = reliable_domains or []
    host = urlparse(url).netloc.lower()
    if any(host == domain or host.endswith("." + domain) for domain in reliable_domains):
        return 10
    if host.endswith(".gov.cn") or host.endswith("court.gov.cn"):
        return 10
    if any(token in host for token in ("court", "gov", "edu")):
        return 6
    return 3 if host else 0


def score_case(text: str, evidence: dict, url: str = "", reliable_domains: list[str] | None = None) -> int:
    score = 0
    if evidence.get("is_trademark_infringement"):
        score += 30
    if evidence.get("mentions_asset_valuation_report"):
        score += 30
    if evidence.get("has_damage_calculation"):
        score += 30
    score += source_reliability_score(url, reliable_domains)

    has_transaction_only_terms = any(term in text for term in PENALTY_TRANSACTION_TERMS)
    has_litigation_context = any(term in text for term in LITIGATION_CONTEXT_TERMS)
    if has_transaction_only_terms and not has_litigation_context:
        score -= 30
    if evidence.get("mentions_asset_valuation_report") and not evidence.get("is_trademark_infringement"):
        score -= 40
    return max(0, min(100, score))
