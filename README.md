<div align="center">

# Expense Ease

### A Virtual CA Assistant for Indian Households

*Making everyday finances easier to understand, one decision at a time.*

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-DB5858?style=for-the-badge&logo=streamlit&logoColor=white)
![Machine Learning](https://img.shields.io/badge/Machine_Learning-6554C0?style=for-the-badge)
![Financial Analytics](https://img.shields.io/badge/Financial_Analytics-168578?style=for-the-badge)

<br>

[![Live Application](https://img.shields.io/badge/Launch_Expense_Ease-5946B5?style=for-the-badge&logo=streamlit&logoColor=white)](https://expense-ease-ca.streamlit.app/)
[![Sample Report](https://img.shields.io/badge/View_Sample_Report-263449?style=for-the-badge&logo=files&logoColor=white)](ExpenseEase-Sample.pdf)

<br>

[Design Case Study](DESIGN.md) &nbsp; · &nbsp;
[Model Evaluation](docs/METHODS.md) &nbsp; · &nbsp;
[Getting Started](START-HERE.md) &nbsp; · &nbsp;
[Automated Tests](tests/)

</div>

---

## Project Overview

Understanding personal finances can be overwhelming, especially for
someone calculating income tax for the first time or managing an
irregular monthly income.

I started Expense Ease with a simple question.

> Can someone with little financial knowledge understand their spending,
> compare tax estimates and make sense of the calculations without
> needing to understand complex financial terminology?

Expense Ease is an interactive financial management application that
brings expense tracking, tax estimation, spending analysis and
financial planning into a single workspace.

Developed as part of my Design Experience coursework, the project
combines machine learning, rule-based calculations and user-centred
interface design to explore how financial information can be made
more accessible.

The application includes a fictional household dataset, allowing
visitors to explore its features without sharing personal information.

---

## Application Preview

Explore the interface through four key features of Expense Ease.

| **Home & Onboarding** | **Financial Dashboard** |
|:---:|:---:|
| [![Home](./home.png)](./home.png) | [![Dashboard](./dashboard.png)](./dashboard.png) |
| Guided navigation for first-time users | Income, expenditure and savings analysis |

| **Tax Planning** | **Forecasting & Analytics** |
|:---:|:---:|
| [![Tax Planner](./tax.png)](./tax.png) | [![Forecast](./forecast.png)](./forecast.png) |
| Guided tax estimation and regime comparison | Spending forecasts and model evaluation |

<p align="center">
  <em>Click any screenshot to view it in full resolution.</em>
</p>

<p align="center">
  <a href="https://expense-ease-ca.streamlit.app/">
    <strong>Explore the Live Application ↗</strong>
  </a>
</p>

---

## Project at a Glance

| Attribute | Details |
|---|---|
| Project Type | Virtual CA and Personal Finance Assistant |
| Domain | FinTech, Machine Learning and Financial Analytics |
| Application | Interactive Web Application |
| Target Audience | Indian households, salaried individuals and freelancers |
| User Modes | Beginner and Advanced |
| Tax Year | 2026–27 |
| Forecasting Approaches | 3 comparative methods |
| Automated Unit Tests | 48 |
| Deployment | Streamlit Community Cloud |
| Development Language | Python |

---

## Explore the Application

The application offers two modes to accommodate different levels
of financial familiarity.

| Beginner Mode | Advanced Mode |
|---|---|
| Guided tax calculations | Detailed tax planning |
| Simplified financial dashboard | Financial forecasting |
| Everyday expense tracking | Unusual payment detection |
| Budget and savings goals | Invoice analysis |
| Financial terminology explained | Compliance planning tools |
| Conversational assistance | Startup financial simulation |

### Try the live application

1. [Launch Expense Ease](https://expense-ease-ca.streamlit.app/).
2. Select **Load sample data** from the homepage.
3. Explore the financial dashboard and spending categories.
4. Open **Calculate my tax** and try the worked example.
5. Switch to **Advanced** mode to explore forecasting and payment analysis.
6. Generate a downloadable financial report.

No account, API key or personal financial documents are required
to explore the demo.

---

## Core Features

### 01. Financial Dashboard

An interactive overview of household finances designed to help
users understand where their money comes from and where it goes.

- Income and expenditure analysis
- Account balance trends
- Category-wise spending distribution
- Savings rate and period comparisons
- Recent transaction history
- Interactive date filters
- Downloadable financial summaries

The dashboard distinguishes between the closing account balance
and the money remaining during a selected period, helping users
interpret both figures correctly.

### 02. Guided Income Tax Estimation

A step-by-step tax planning interface that introduces financial
concepts through straightforward questions and worked examples.

- Old and new tax regime comparison
- Annual income and deduction inputs
- Standard deduction calculations for supported scenarios
- Eligible deduction inputs and tax credits
- Estimated annual tax liability
- Tax already paid and remaining liability
- Transparent calculation breakdowns

The calculation engine uses explicit Python rules, allowing users
to inspect how an estimate was produced.

#### Illustrative calculation

| Particulars | Amount |
|---|---:|
| Estimated Annual Tax | ₹26,000 |
| Tax Already Deducted | ₹20,000 |
| **Remaining Estimated Liability** | **₹6,000** |

This example demonstrates how an annual tax estimate differs
from the amount remaining to be paid.

[Explore the Tax Calculation Engine](scenarios.py)

### 03. Intelligent Expense Categorisation

Transaction descriptions are often abbreviated, inconsistent
or difficult to interpret.

Expense Ease uses text similarity and predefined category rules
to suggest appropriate expense categories.

| Transaction Description | Suggested Category |
|---|---|
| UPI BLINKIT | Groceries |
| UPI ZOMATO | Dining |
| NEFT RENT LANDLORD | Rent |
| METRO CARD | Transport |
| Unclear UPI Transfer | Manual Review |

Users can review and correct suggestions before adding transactions
to their financial records.

[Explore the Classification Model](merchant_model.py)

### 04. Spending Forecasts and Payment Review

The application examines historical transactions to identify
spending patterns and estimate upcoming expenditure.

- Weekly spending forecasts
- Comparative forecast evaluation
- Monthly cash flow projections
- Repeated payment identification
- Unusually large transaction detection
- Category-level spending comparisons

Potentially unusual payments are presented for human review,
together with the reasons they were flagged.

[Explore the Analytics Engine](insights_engine.py)

### 05. Budgeting and Financial Goals

Users can explore how everyday spending decisions affect their
longer-term financial objectives.

- Monthly budget planning
- Savings targets
- Emergency fund planning
- Goal progress monitoring
- Spending insights

### 06. Ask Expense Ease

A conversational interface that allows users to explore their
financial records through everyday questions.

Examples include

> How much did I spend on dining this month?

> And last month?

> Kitna paisa bacha?

The assistant supports selected English and Hinglish queries,
short follow-up questions and explanations from a curated
collection of financial notes.

It uses local processing and predefined calculations without
requiring an external generative AI service.

[Explore the Assistant](assistant.py)

### 07. Statement Import and Financial Reports

The application supports multiple ways of entering and reviewing
financial information.

| Format | Functionality |
|---|---|
| CSV | Transaction import |
| Excel | Spreadsheet processing |
| Text-based PDF | Statement extraction |
| Manual Entry | Individual income and expense records |
| PDF Export | Downloadable financial summary |

[Statement Processing](statements.py) ·
[Report Generation](report.py) ·
[Sample Financial Report](ExpenseEase-Sample.pdf)

---

## Machine Learning and Analytics

Machine learning is applied to problems where historical patterns
and transaction descriptions can provide useful information.
Tax calculations are handled separately through explicit rules.

| Application | Methodology |
|---|---|
| Expense Categorisation | Character-level TF-IDF |
| Merchant Matching | Cosine Similarity |
| Category Prediction | Nearest-Neighbour Matching |
| Unusual Payment Detection | Isolation Forest |
| Duplicate Payment Detection | Rule-Based Pattern Matching |
| Spending Forecasting | Comparative Historical Forecasting |
| Conversational Assistance | Text Retrieval and Query Matching |
| Tax Estimation | Deterministic Rule-Based Calculations |

### Expense Categorisation Evaluation

I compared a keyword-based approach with a text similarity model
using a small collection of hand-written transaction descriptions.

| Evaluation Metric | Result |
|---|---:|
| Held-out Test Examples | 30 |
| Correct Keyword Baseline Matches | 5 |
| Correct Model Suggestions | 21 |
| Transactions Referred for Review | 9 |
| Correct Automatic Classification Coverage | 70% |

One of the most useful outcomes of this experiment was understanding
when the application should ask for clarification.

An ambiguous transaction description may contain too little
information to identify its purpose reliably. In such cases,
Expense Ease allows the user to confirm the category.

The evaluation uses a small synthetic dataset with some shared
vocabulary across training and evaluation examples. Performance
on unfamiliar banking descriptions requires further validation.

### Spending Forecast Evaluation

Three forecasting approaches were evaluated across eight weeks
of fictional household transactions.

<div align="center">

<img src="docs/forecast.svg" alt="Comparison of weekly spending forecast errors" width="850">

*Figure 1. Comparison of average weekly forecasting errors.*

</div>

The calendar-based approach benefited from recurring monthly
expenses in the sample household. Its performance may differ
for households with irregular spending patterns.

[View Evaluation Methodology](docs/METHODS.md) ·
[Run the Benchmark](benchmark.py)

---

## System Architecture

```mermaid
flowchart TD
    A[User Interface] --> B[Manual Entry and Statement Import]
    B --> C[Data Cleaning and Validation]
    C --> D[Transaction Ledger]

    D --> E[Expense Categorisation]
    D --> F[Forecasting and Payment Review]
    D --> G[Budget and Savings Analysis]

    A --> H[Guided Tax Inputs]
    H --> I[Rule-Based Tax Engine]

    E --> J[Financial Dashboard]
    F --> J
    G --> J
    I --> J

    J --> K[Financial Reports]
    J --> L[Conversational Assistant]

    style A fill:#EDE9FE,stroke:#7864CE,color:#28204A
    style D fill:#D8F3EC,stroke:#178578,color:#163B35
    style I fill:#FCE9D9,stroke:#D78B45,color:#593B24
    style J fill:#EDE9FE,stroke:#7864CE,color:#28204A
    style K fill:#D8F3EC,stroke:#178578,color:#163B35
    style L fill:#D8F3EC,stroke:#178578,color:#163B35
```

The application separates transaction processing, financial
calculations, machine learning and interface components into
individual Python modules.

This makes it easier to test calculations independently and
update individual features as the project evolves.

---

## Design Experience

Expense Ease was developed using a design thinking approach,
with particular attention to first-time users and people who
may be unfamiliar with financial terminology.

### Design Thinking Process

| Stage | Approach |
|---|---|
| **Empathise** | Explore difficulties associated with financial planning and tax calculations. |
| **Define** | Identify barriers created by fragmented financial information and unfamiliar terminology. |
| **Ideate** | Explore guided forms, interactive dashboards and conversational assistance. |
| **Prototype** | Develop wireframes and a functional Streamlit application. |
| **Test** | Evaluate calculations, navigation, transaction handling and interface behaviour. |
| **Iterate** | Refine information hierarchy, navigation and financial explanations. |

### Key Design Decisions

| Design Challenge | Implemented Solution |
|---|---|
| Financial terminology feels intimidating | Plain-language navigation and explanations |
| Too many features on the first screen | Separate Beginner and Advanced modes |
| Users may hesitate to upload bank statements | Built-in fictional household demo |
| Tax calculations can be difficult to follow | Guided questions and calculation breakdowns |
| Automated predictions may be uncertain | Editable suggestions and manual review |
| Financial dashboards can become overwhelming | Structured cards, selective colour accents and interactive charts |

The visual design uses a light colour palette with lavender,
teal and warm accent colours to keep financial information
readable and approachable.

[Read the Complete Design Case Study](DESIGN.md)

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Application Framework | Streamlit |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas, NumPy |
| Data Visualisation | Plotly |
| Text Processing | TF-IDF, Cosine Similarity |
| Anomaly Detection | Isolation Forest |
| PDF Processing | pdfplumber |
| Report Generation | ReportLab |
| Excel Processing | OpenPyXL, xlrd |
| Testing | Python unittest |
| Continuous Integration | GitHub Actions |
| Version Control | Git, GitHub |
| Deployment | Streamlit Community Cloud |

---

## Repository Structure

| File / Directory | Purpose |
|---|---|
| [`app.py`](app.py) | Main application and navigation |
| [`welcome.py`](welcome.py) | Landing page and onboarding |
| [`overview.py`](overview.py) | Financial dashboard |
| [`ledger.py`](ledger.py) | Transaction management |
| [`categories.py`](categories.py) | Expense categorisation rules |
| [`merchant_model.py`](merchant_model.py) | Machine learning classification |
| [`insights_engine.py`](insights_engine.py) | Forecasting and payment analysis |
| [`insights_view.py`](insights_view.py) | Interactive analytics interface |
| [`scenarios.py`](scenarios.py) | Tax estimation and financial scenarios |
| [`assistant.py`](assistant.py) | Conversational assistance |
| [`guide.py`](guide.py) | Guided tax planning |
| [`statements.py`](statements.py) | Statement extraction and processing |
| [`report.py`](report.py) | Financial PDF generation |
| [`benchmark.py`](benchmark.py) | Reproducible forecasting evaluation |
| [`demo.csv`](demo.csv) | Fictional transaction dataset |
| [`merchant_examples.csv`](merchant_examples.csv) | Merchant classification examples |
| [`tests/`](tests/) | Automated unit tests |
| [`docs/`](docs/) | Technical documentation and evaluation |
| [`DESIGN.md`](DESIGN.md) | Design Experience case study |
| [`requirements.txt`](requirements.txt) | Python dependencies |

---

## Installation and Setup

### Prerequisites

- Python 3.12 or 3.13
- Git
- VS Code or another Python development environment

### 1. Clone the repository

```bash
git clone https://github.com/Shubhikhandelwal07/expense-ease.git
cd expense-ease
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Launch the application

```bash
python -m streamlit run app.py --server.port 8517
```

Open [http://localhost:8517](http://localhost:8517) in your browser.

### Quick Start for Windows

Windows users can also launch the application directly using
the included startup script.

```powershell
.\Start-ExpenseEase.cmd
```

The script creates a virtual environment and installs the required
dependencies on the first launch.

---

## Testing and Validation

[![Expense Ease Tests](https://github.com/Shubhikhandelwal07/expense-ease/actions/workflows/tests.yml/badge.svg)](https://github.com/Shubhikhandelwal07/expense-ease/actions/workflows/tests.yml)

The project includes **48 automated unit tests** covering
financial calculations, transaction processing and application
logic.

| Testing Area | Coverage |
|---|---|
| Tax Estimation | Supported tax scenarios and calculations |
| Transaction Processing | Ledger operations and validation |
| Expense Categorisation | Category matching and review behaviour |
| Financial Dashboard | Financial summaries and calculations |
| Forecasting | Historical estimates and evaluation |
| Payment Review | Unusual transaction identification |
| Conversational Assistant | Supported queries and follow-ups |
| PDF Reporting | Report generation and financial summaries |

### Run the automated tests

```bash
python -m unittest discover -v
```

### Evaluate expense categorisation

```bash
python merchant_model.py
```

### Reproduce the forecasting benchmark

```bash
python benchmark.py
```

The forecasting benchmark uses a fixed synthetic ledger dated
31 December 2026 to support reproducible evaluation.

GitHub Actions automatically runs the unit tests on Python 3.13
for pushes and pull requests.

[View Test Suite](tests/) ·
[View GitHub Actions](https://github.com/Shubhikhandelwal07/expense-ease/actions)

---

## Privacy and Responsible Use

Financial information is sensitive. The application includes
several design choices intended to reduce unnecessary data exposure.

- No account registration required.
- Fictional datasets available for demonstrations.
- Session-based transaction storage.
- User-controlled session clearing.
- No external generative AI API required.
- Merchant names excluded from generated financial reports.

Uploaded documents are processed by the Streamlit server.
The public demonstration should be used with fictional or
appropriately redacted information.

The application does not currently provide authenticated,
secure long-term financial document storage.

---

## Limitations

Expense Ease is an academic prototype developed for financial
education, analysis and planning.

- Tax estimation covers selected resident individual scenarios
  for Tax Year 2026–27.
- Capital gains, cryptocurrency, foreign income and other
  specialised tax cases require separate assessment.
- Machine learning experiments use limited synthetic datasets.
- Spending forecasts depend on the quality and consistency
  of historical transactions.
- Unusual payment alerts require human interpretation and
  cannot establish fraudulent activity.
- The conversational assistant supports a defined set of queries.

Tax estimates are illustrative and should be independently
verified before making financial decisions. The application
does not file income tax returns or replace professional advice.

[Technical Limitations and References](docs/METHODS.md)

---

## Future Development

- [ ] Expand merchant classification using diverse, anonymised transaction data.
- [ ] Evaluate forecasting models across multiple household spending patterns.
- [ ] Introduce OCR for scanned receipts and invoices.
- [ ] Extend multilingual financial assistance.
- [ ] Expand tax scenario coverage with expert-reviewed rules.
- [ ] Conduct structured usability testing with first-time taxpayers.
- [ ] Improve accessibility and mobile responsiveness.

---

## What I Learned

Building Expense Ease helped me understand how closely analytical
accuracy and interface design are connected.

A financial calculation may be mathematically correct and still
be confusing to someone seeing it for the first time. Designing
the guided tax planner encouraged me to think more carefully about
the order in which information is presented and explained.

Working with transaction classification also taught me the value
of acknowledging uncertainty. Giving users the opportunity to
review an unfamiliar transaction became an important part of
the application.

The project brought together several areas of my undergraduate
studies, including machine learning, data visualisation, software
development and design thinking.

---

<div align="center">

## Author

### Shubhi Khandelwal

B.Tech in Artificial Intelligence & Data Science  
SVKM’s NMIMS, Indore · Class of 2028

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/shubhi-khandelwal-a6811636a/)
[![GitHub](https://img.shields.io/badge/GitHub-24292F?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Shubhikhandelwal07)
[![Email](https://img.shields.io/badge/Email-6554C0?style=for-the-badge&logo=gmail&logoColor=white)](mailto:shubhikhandelwalnmims7@gmail.com)

---

**Expense Ease · Design Experience Project · NMIMS Indore**

[Explore the Live Application](https://expense-ease-ca.streamlit.app/)

</div>
