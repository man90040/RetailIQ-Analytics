# RetailIQ — European Retail Analytics

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)

## Overview

An end-to-end business intelligence and data analytics
portfolio project simulating European retail operations
across five markets from January 2024 to November 2026.

RetailIQ demonstrates relational database design,
data transformation, advanced SQL, PostgreSQL migration,
business KPI analysis and interactive dashboards.

All customer and business data is synthetic.

## Key Business Metrics

| Metric | Baseline |
|---|---:|
| Orders | 40,000 |
| Order Lines | 79,982 |
| Customers | 8,000 |
| Products | 100 |
| European Markets | 5 |
| Revenue | EUR 11,589,806.25 |
| Gross Profit | EUR 3,755,921.54 |
| Gross Margin | 32.41% |

These metrics represent simulated business performance.

## Architecture

```mermaid
flowchart TD
    A[Python Data Generator] --> B[CSV Datasets]
    A --> C[SQLite Database]
    C --> D[SQL Analytical Views]
    C --> E[PostgreSQL Migration]
    E --> F[Advanced SQL Analysis]
    D --> G[Streamlit Dashboard]
    B --> H[Power BI Modeling Guide]
    B --> I[Jupyter Analysis]
    C --> J[Automated Tests]
```

## Key Features

- Interactive business intelligence dashboard
- Revenue and gross margin analysis
- Monthly and regional sales performance
- Customer and product analytics
- Repeat purchase analysis
- Delivery performance analysis
- Advanced SQL window functions
- Cumulative revenue calculations
- SQLite to PostgreSQL migration
- Financial data reconciliation
- Automated data validation

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python, SQL |
| Databases | PostgreSQL, SQLite |
| Data Processing | Pandas |
| Visualization | Streamlit, Plotly |
| Exploration | Jupyter Notebook |
| Business Intelligence | Power BI modeling concepts |
| Testing | Python unittest |
| Version Control | Git |

## Project Structure

```text
RetailIQ/
├── app.py
├── data/
├── notebooks/
├── powerbi/
├── python/
│   ├── build.py
│   └── migrate_to_postgres.py
├── reports/
├── sql/
│   ├── schema.sql
│   ├── views.sql
│   ├── analysis.sql
│   └── postgres_advanced_analysis.sql
├── tests/
├── requirements.txt
└── README.md
```

## Getting Started

```bash
git clone https://github.com/man90040/RetailIQ-Analytics.git
cd RetailIQ-Analytics

python3 -m venv .venv
source .venv/bin/activate

python -m pip install -r requirements.txt
python python/build.py
python -m unittest discover -s tests -v
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

## PostgreSQL Integration

The project includes a migration workflow from SQLite
to PostgreSQL and advanced analytical SQL queries.

PostgreSQL is optional for running the dashboard.
The migration requires a configured local PostgreSQL
database.

## Data Quality

Automated tests cover:

- Database key integrity
- Order validation
- Revenue reconciliation
- Order status validation

SQLite and PostgreSQL financial results were
reconciled during development.

## Business Metric Definitions

Monetary values are stored as integer euro cents.
Returned and cancelled orders have zero recognized
revenue and cost.

Gross profit excludes logistics, overhead, taxes
and return handling.

Delivery measures include returned shipments but
exclude cancellations.

Customer repeat rate is calculated within the
selected period, not lifetime retention.

## Power BI

A Power BI modeling guide and DAX specifications
are included.

The interactive dashboard is implemented using
Streamlit. A native Power BI PBIX report is not
currently included.

## Development Notes

AI-assisted portfolio project developed, executed
and validated in a local macOS environment.

This is a reproducible analytics simulation,
not a production commercial data platform.

## Author

**Mansingh Suryavanshi**

Software Engineer | Android Development | Data Analytics

- [GitHub](https://github.com/man90040)
- [LinkedIn](https://www.linkedin.com/in/ermansingh/)
