# EduPro Learner Insights

A descriptive analytics project for understanding learner demographics and course enrollment behavior. It includes a Streamlit dashboard, a validated Excel-to-analysis pipeline, focused tests, a research report, and an executive summary.

## What is included

- `app.py` — interactive Streamlit dashboard with age, gender, date-range, course category, and course level filters.
- `analysis.py` — workbook loading, schema checks, privacy-minimized joins, age segmentation, and activity measures.
- `export_utils.py` — privacy-minimized aggregated CSV and PowerPoint summary exports.
- `data/EduPro Online Platform.xlsx` — the supplied source workbook.
- `docs/research_report.md` — analysis approach, findings, interpretation, and recommendations.
- `docs/executive_summary.md` — concise non-technical summary for stakeholders.
- `test_analysis.py` — tests for age boundaries, joins, data quality, privacy, and activity calculations.
- `test_exports.py` — tests for date filtering and aggregated download outputs.
- `docs/research_report.md` — detailed method, measured findings, interpretation, and recommendations.
- `docs/executive_summary.md` — concise summary and next steps for stakeholders.

The dashboard also offers a transaction date-range filter, an age-group × course-level heatmap,
an aggregated monthly CSV download, and a four-slide PowerPoint summary. Downloads contain
grouped enrollment counts, not learner names, IDs, or transaction IDs.

The analysis uses the Users, Courses, and Transactions sheets. The Teachers sheet is retained in the source workbook but is outside the scope of the supplied learner-focused questions.

## Run locally

Use Python 3.10 or later.

```powershell
cd C:\Users\LENOVO\Desktop\Edupro
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit. The project looks for `data/EduPro Online Platform.xlsx` by default. To use a different workbook:

```powershell
$env:EDUPRO_DATA_PATH = "C:\path\to\EduPro Online Platform.xlsx"
python -m streamlit run app.py
```

Run the focused tests with:

```powershell
python -m pytest -q
```

## Definitions and data handling

- An **enrollment** is one row in Transactions, including a zero-amount/free-course transaction. The data does not establish course completion.
- An **active learner** has at least one valid enrollment row after the selected filters.
- Age bands are Under 18, 18-25, 26-35, 36-45, and 46+. The source brief's “36-45” and “45+” overlap at age 45; using 46+ avoids double counting.
- Transactions whose user or course key is absent from the corresponding dimension are excluded from joined enrollment analysis and counted in Data quality.
- Repeated transactions are counted as separate events; the analysis does not assume that repeat enrollment is a duplicate.
- User names, email addresses, and teacher personal details are not loaded into the analysis table or displayed. Keep the source workbook private and share it only with authorized recipients.

This is descriptive analysis, not a predictive model or a causal study. Enrollment counts should not be read as evidence of completion, learning outcomes, or unmet demand.
