# Expense Ease

**Virtual CA assistant for Indian households** · Design Experience · NMIMS Indore

[Run the demo](START-HERE.md)　·　[Sample report](ExpenseEase-Sample.pdf)　·　[Design decisions](DESIGN.md)　·　[Model evaluation](docs/METHODS.md)

A first-time taxpayer sees an annual tax estimate of ₹26,000. Their employer has already deducted ₹20,000. How much is left to pay?

Expense Ease walks through that example one question at a time. The same idea shapes the dashboard, which separates money left during a period from the total account balance. Both demos work with fictional data and require no account or API key.

## Try it locally

Use Python 3.12 or 3.13. On Windows, open the project folder and run **Start-ExpenseEase.cmd**. The first launch installs dependencies into a local virtual environment. Open [localhost:8517](http://localhost:8517).

For macOS or Linux, run the following in the project folder.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py --server.address localhost --server.port 8517
```

## Explore the prototype

| Start here | Try this |
|---|---|
| Home | Load the sample household, change the date range and export a one-page PDF. |
| My money | Compare a pizza order with an ambiguous UPI transfer. Edit a suggested category. |
| Calculate my tax | Open the worked example. Compare annual estimates and payments under both regimes. |
| Ask Expense Ease | Ask “Dining this month” and then “And last month?” or try “Kitna paisa bacha?” |
| Advanced → Forecast & Alerts | Compare weekly errors. Preview three fictional cafe transactions without altering the ledger. |

## What the experiments showed

![Average errors for three weekly forecasts using fictional household data](docs/forecast.svg)

The calendar estimate benefited from regular monthly bills in this sample. The smallest error on these eight weeks may not carry over to another household.

For expense categorisation, a character-based nearest-neighbour model assigned **21 of 30** held-out examples correctly. Nine descriptions were left for review. A keyword baseline matched five. The examples are hand-written and share some vocabulary across splits.

## How it works

- [Expense suggestions](merchant_model.py) use character TF-IDF, cosine similarity and a review threshold. [Payment review](insights_engine.py) combines explicit checks with Isolation Forest.
- [Local Q&A](assistant.py) supports selected English and Hinglish questions. It uses ledger calculations, short follow-ups and retrieval from a small set of tax notes. It has no generative model or live web lookup.
- [Tax calculations](scenarios.py) use explicit rules shared by the guided and advanced screens. [The PDF exporter](report.py) omits merchant names and includes annual tax only when selected.

## Scope and privacy

Use fictional data. This academic prototype covers selected resident individual scenarios for tax year 2026–27. It does not file returns, verify legal eligibility or provide certified advice. Capital gains, crypto, foreign income and several other cases need separate review. Payment flags cannot establish fraud.

Uploads are processed by the Streamlit server. The demo has no authentication or secure long-term vault. The sample data and the report in this repository are fictional. See [limitations and official references](docs/METHODS.md).

## Reproduce the checks

Run these from the repository root with the virtual environment active.

```bash
python -m unittest discover -v
python merchant_model.py
python benchmark.py
```

The benchmark regenerates the chart from a fixed synthetic ledger dated 31 December 2026. The in-app demo uses the date on the machine running it. A GitHub Actions workflow runs the unit tests on Python 3.13.

**Shubhi Khandelwal** · B.Tech Artificial Intelligence & Data Science · SVKM’s NMIMS, Indore
