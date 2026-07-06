# trademark-case-finder

`trademark-case-finder` 是一个 Python 爬虫与文本筛选项目，用于从**手动输入的公开网页和公开 PDF URL** 中，检索可能同时具备以下特征的案例：

1. 商标侵权案件或相关纠纷；
2. 披露资产评估报告、评估机构、报告编号等信息；
3. 包含赔偿测算、侵权获利、销售收入、利润率、许可使用费或赔偿金额等数据。

> 合规边界：本项目只使用普通 HTTP 请求访问公开网页和公开 PDF，不绕过登录、验证码、付费墙或任何访问控制。请不要把非公开、需要授权或需要付费的 URL 放入输入文件。

## 文件结构

```text
README.md
requirements.txt
config/queries.yml
config/sources.yml
input/urls.txt
output/.gitkeep
src/main.py
src/fetch_docs.py
src/parse_html.py
src/parse_pdf.py
src/extract_evidence.py
src/score_cases.py
src/export_excel.py
tests/test_score_cases.py
```

## 1. 如何安装

建议使用 Python 3.10 或更高版本。

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

主要依赖包括：

- `requests`：获取公开网页和公开 PDF；
- `beautifulsoup4`、`trafilatura`：解析 HTML 正文；
- `pdfplumber`、`pypdf`：解析 PDF 文本；
- `pandas`、`openpyxl`：导出 CSV 和 Excel；
- `PyYAML`：读取关键词与来源配置。

## 2. 如何运行

先把待检索的 URL 写入 `input/urls.txt`，然后运行：

```bash
python src/main.py
```

运行完成后会生成：

- `output/candidate_cases.csv`
- `output/candidate_cases.xlsx`

也可以指定自定义路径：

```bash
python src/main.py \
  --urls input/urls.txt \
  --queries config/queries.yml \
  --sources config/sources.yml \
  --output output
```

## 3. 如何把 URL 放进 input/urls.txt

`input/urls.txt` 每行填写一个公开 URL。空行和以 `#` 开头的注释会被忽略。

示例：

```text
# 公开 HTML 页面
https://example.com/public-case-page.html

# 公开 PDF 文件
https://example.com/public-report.pdf
```

请确保：

- URL 是公开可访问的网页或 PDF；
- 不需要登录；
- 不需要验证码；
- 不在付费墙之后；
- 不违反目标网站的访问规则。

## 4. 如何查看 output/candidate_cases.xlsx

运行 `python src/main.py` 后，使用 Excel、WPS、LibreOffice 或其他电子表格软件打开：

```text
output/candidate_cases.xlsx
```

Excel 字段包括：

| 字段 | 含义 |
| --- | --- |
| `case_name` | 从网页标题或正文首句提取的候选案例名称 |
| `url` | 原始公开 URL |
| `source_type` | `html` 或 `pdf` |
| `is_trademark_infringement` | 是否命中商标侵权场景词 |
| `mentions_asset_valuation_report` | 是否命中资产评估报告相关词 |
| `report_name` | 可能包含评估报告名称的证据句 |
| `report_number` | 可能的“评报字”等报告编号 |
| `appraisal_firm` | 可能的资产评估机构名称 |
| `has_damage_calculation` | 是否命中赔偿测算或金额数据 |
| `compensation_amount` | 可能的赔偿金额或金额表达 |
| `key_numbers` | 文本中提取的关键金额、比例等数字 |
| `evidence_sentences` | 命中关键词的证据句 |
| `score` | 0-100 相关性评分 |
| `notes` | 抓取错误或其他备注 |

建议按 `score` 从高到低查看，并人工核验 `evidence_sentences`、`report_name`、`report_number`、`compensation_amount` 等字段。

## 5. 如何判断一个案例是否合格

一个高质量候选案例通常需要同时满足以下条件：

### A. 侵权场景明确

正文应出现至少一种侵权场景词，例如：

- 商标侵权；
- 侵害商标权纠纷；
- 不正当竞争；
- 反向混淆；
- 侵权损害赔偿；
- 赔偿数额；
- 赔偿金额。

### B. 评估报告披露明确

正文应出现资产评估相关信息，例如：

- 资产评估报告；
- 评估报告；
- 评报字；
- 资产评估有限公司；
- 知识产权侵权损害评估；
- 商标价值评估；
- 商标贡献率；
- 利润贡献率；
- 法院委托评估。

如果能提取到 `report_number` 或 `appraisal_firm`，通常更值得进一步人工核验。

### C. 赔偿测算数据充分

正文应包含赔偿测算或经济数据，例如：

- 侵权获利；
- 销售收入、销售额；
- 净利润、毛利率、营业利润；
- 贡献率；
- 许可使用费；
- 合理开支；
- 法定赔偿、惩罚性赔偿；
- 万元、亿元等金额单位。

### D. 评分参考

评分满分 100 分：

- 商标侵权命中：30 分；
- 资产评估报告命中：30 分；
- 赔偿测算数据命中：30 分；
- 来源可靠性：10 分。

扣分规则：

- 如果出现“商标转让、出资、并购、重组、质押”，但没有“侵权、赔偿、纠纷”，扣 30 分；
- 如果只是普通商标权价值评估报告，不是侵权场景，扣 40 分。

一般建议：

- `score >= 80`：优先人工复核；
- `score 60-79`：可能相关，但需要检查证据句是否真的属于侵权案件；
- `score < 60`：通常相关性不足，除非证据句显示明显遗漏。

## 配置说明

- `config/queries.yml`：维护三组关键词和扣分词；
- `config/sources.yml`：维护可靠来源域名和请求参数；
- `input/urls.txt`：手动 URL 输入；
- `output/`：导出结果目录。

## 运行测试

```bash
pytest
```
