"""Extract structured evidence from case text."""
from __future__ import annotations

import re
from dataclasses import dataclass, field


SENTENCE_SPLIT_RE = re.compile(r"(?<=[。！？；;!?])\s*|\n+")
REPORT_NUMBER_RE = re.compile(r"[\u4e00-\u9fa5A-Za-z0-9（）()\[\]【】]{0,20}评报字[\u4e00-\u9fa5A-Za-z0-9（）()\[\]【】第号\-]{2,60}")
FIRM_RE = re.compile(r"[\u4e00-\u9fa5A-Za-z0-9（）()]{2,40}资产评估(?:有限责任公司|有限公司|公司)")
AMOUNT_RE = re.compile(r"(?:赔偿(?:金额|数额)?|经济损失|损害赔偿|法定赔偿|惩罚性赔偿)?[^。；，,]{0,20}?([0-9]+(?:\.[0-9]+)?\s*(?:万元|亿元|元))")
NUMBER_RE = re.compile(r"[0-9]+(?:\.[0-9]+)?\s*(?:万元|亿元|元|%|％)")


@dataclass
class Evidence:
    case_name: str = ""
    is_trademark_infringement: bool = False
    mentions_asset_valuation_report: bool = False
    report_name: str = ""
    report_number: str = ""
    appraisal_firm: str = ""
    has_damage_calculation: bool = False
    compensation_amount: str = ""
    key_numbers: str = ""
    evidence_sentences: str = ""
    notes: str = ""
    keyword_hits: dict[str, list[str]] = field(default_factory=dict)


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in SENTENCE_SPLIT_RE.split(text) if s and s.strip()]


def keyword_hits(text: str, groups: dict[str, list[str]]) -> dict[str, list[str]]:
    return {name: [kw for kw in words if kw in text] for name, words in groups.items()}


def evidence_sentences(text: str, all_keywords: list[str], limit: int = 8) -> list[str]:
    selected: list[str] = []
    for sentence in split_sentences(text):
        if any(keyword in sentence for keyword in all_keywords):
            selected.append(sentence[:300])
        if len(selected) >= limit:
            break
    return selected


def extract_case_name(title: str, text: str) -> str:
    if title:
        return title[:120]
    first = next((s for s in split_sentences(text) if s), "")
    return first[:120]


def extract_evidence(title: str, text: str, groups: dict[str, list[str]]) -> Evidence:
    hits = keyword_hits(text, groups)
    all_keywords = [kw for words in groups.values() for kw in words]
    sentences = evidence_sentences(text, all_keywords)
    report_number = (REPORT_NUMBER_RE.search(text) or [""])[0]
    appraisal_firm = (FIRM_RE.search(text) or [""])[0]
    amounts = AMOUNT_RE.findall(text)
    numbers = NUMBER_RE.findall(text)
    report_name = ""
    for sentence in split_sentences(text):
        if "评估报告" in sentence or "资产评估报告" in sentence:
            report_name = sentence[:160]
            break
    return Evidence(
        case_name=extract_case_name(title, text),
        is_trademark_infringement=bool(hits.get("infringement")),
        mentions_asset_valuation_report=bool(hits.get("valuation_report")),
        report_name=report_name,
        report_number=report_number,
        appraisal_firm=appraisal_firm,
        has_damage_calculation=bool(hits.get("damage_calculation") or amounts),
        compensation_amount="; ".join(dict.fromkeys(amounts[:5])),
        key_numbers="; ".join(dict.fromkeys(numbers[:20])),
        evidence_sentences="\n".join(sentences),
        keyword_hits=hits,
    )
