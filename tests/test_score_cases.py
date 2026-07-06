import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.score_cases import score_case, source_reliability_score


def test_full_score_for_reliable_complete_case():
    text = "商标侵权纠纷中披露资产评估报告，包含销售收入、净利润和赔偿金额。"
    evidence = {
        "is_trademark_infringement": True,
        "mentions_asset_valuation_report": True,
        "has_damage_calculation": True,
    }
    assert score_case(text, evidence, "https://example.court.gov.cn/case", ["court.gov.cn"]) == 100


def test_penalizes_transaction_only_valuation():
    text = "本资产评估报告用于商标转让和质押，不涉及交易之外事项。"
    evidence = {
        "is_trademark_infringement": False,
        "mentions_asset_valuation_report": True,
        "has_damage_calculation": False,
    }
    assert score_case(text, evidence, "https://example.com/report") == 0


def test_source_reliability_for_configured_domain():
    assert source_reliability_score("https://sub.gov.cn/doc", ["gov.cn"]) == 10
