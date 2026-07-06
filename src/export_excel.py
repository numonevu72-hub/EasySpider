"""Export candidate cases to CSV and Excel."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

COLUMNS = [
    "case_name",
    "url",
    "source_type",
    "is_trademark_infringement",
    "mentions_asset_valuation_report",
    "report_name",
    "report_number",
    "appraisal_firm",
    "has_damage_calculation",
    "compensation_amount",
    "key_numbers",
    "evidence_sentences",
    "score",
    "notes",
]


def export_results(rows: list[dict], output_dir: str | Path = "output") -> tuple[Path, Path]:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    dataframe = pd.DataFrame(rows, columns=COLUMNS).sort_values("score", ascending=False) if rows else pd.DataFrame(columns=COLUMNS)
    csv_path = output_path / "candidate_cases.csv"
    excel_path = output_path / "candidate_cases.xlsx"
    dataframe.to_csv(csv_path, index=False, encoding="utf-8-sig")
    dataframe.to_excel(excel_path, index=False)
    return csv_path, excel_path
