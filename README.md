# OpsLens — Business Analytics API

A Python, PostgreSQL, and FastAPI project that transforms retail transaction data into queryable business insights through a structured data-cleaning and analytics workflow.

## Overview

**OpsLens** demonstrates how raw retail data can be cleaned, stored in a relational database, analyzed using SQL, and exposed through a REST API.

The project uses the [UCI Online Retail dataset](https://archive.ics.uci.edu/dataset/352/online+retail), which contains transactions from a UK-based online retailer.

### Key results

| Metric | Result |
|---|---:|
| Raw dataset rows | 541,909 |
| Cleaned dataset rows | 526,052 |
| Distinct invoices | 20,726 |
| Total revenue | £10,642,110.80 |
| Average Order Value (AOV) | £513.47 |

These figures describe the current processed dataset and database analysis.

## Tech Stack

- **Language:** Python
- **Data processing:** Pandas, NumPy
- **Database:** PostgreSQL
- **Database integration:** SQLAlchemy, Psycopg2
- **API:** FastAPI, Pydantic
- **Testing:** Pytest, HTTPX
- **Data source:** UCI Machine Learning Repository

## Project Architecture

```text
UCI Online Retail Dataset
          |
          v
  Data Understanding
          |
          v
    Data Cleaning
          |
          v
  Processed Retail Data
          |
          v
      PostgreSQL
          |
          v
   SQL Aggregations
          |
          v
     FastAPI REST API
          |
          v
    API Tests / Swagger
```

## API Endpoints

The API currently provides the following endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API welcome message and running status |
| GET | `/analytics/summary` | Overall business summary metrics |
| GET | `/analytics/top-products` | Highest-revenue products |
| GET | `/analytics/monthly-revenue` | Revenue aggregated by month |
| GET | `/analytics/countries` | Country-level sales analytics |

### Interactive API documentation

Once the application is running locally, open:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

Use these interfaces to explore endpoints and inspect their responses.

## Business Questions

OpsLens supports analysis of questions such as:

- What is the total revenue and average order value?
- Which products generate the most revenue?
- How does revenue change over time?
- Which countries contribute most to sales?
- How can transaction-level data be transformed into useful business metrics?

## Project Structure

```text
OpsLens/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
├── scripts/
│   └── data_profiling.py
├── src/
│   ├── api/
│   │   └── main.py
│   ├── data/
│   │   ├── cleaning.py
│   │   ├── exception.py
│   │   └── logger.py
│   └── database/
│       └── connection.py
├── tests/
│   └── test_api.py
├── test_db_connection.py
├── requirements.txt
├── README.md
└── .gitignore
```

The project structure may evolve as additional analytics and deployment features are developed.

## Getting Started

### Prerequisites

- Python 3.11 or a compatible Python version
- PostgreSQL
- Git
- The UCI Online Retail dataset

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd OpsLens
```

Replace the placeholder with your actual repository URL.

### 2. Create a virtual environment

On Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create a PostgreSQL database named `opslens`, then configure the database environment variables in the terminal where you will run the application:

```powershell
$env:DB_USER = "postgres"
$env:DB_NAME = "opslens"
$env:DB_HOST = "localhost"
$env:DB_PORT = "5432"

$secure = Read-Host "Enter your PostgreSQL password" -AsSecureString
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password
```

Replace the username or database settings if your local PostgreSQL configuration differs. Enter your password only at the secure prompt; never commit database credentials to Git.

### 5. Prepare the data

Download the Online Retail dataset from the UCI source linked above.

Place the raw Excel file at:

```text
data/raw/Online Retail.xlsx
```

Run the data-cleaning workflow and load the resulting processed data into the PostgreSQL `retail_sales` table before starting the API. Ensure that the table's schema matches the queries in the application.

The processed CSV is generated locally and is excluded from version control.

### 6. Start the API

From the project root, with the virtual environment activated and database variables configured:

```powershell
python -m uvicorn src.api.main:app --reload
```

The API should be available at `http://127.0.0.1:8000`.

Visit `/docs` to explore the available endpoints.

## Running Tests

With the dependencies installed, run:

```powershell
python -m pytest -v
```

The current test suite contains five API tests covering:

- Home endpoint
- Analytics summary
- Top products
- Monthly revenue
- Country analytics

**Latest recorded result:** 5 tests passed. Run the tests again after making changes to confirm the current result.

## Data Considerations

- The processed dataset contains 526,052 rows.
- Revenue metrics are calculated from the processed retail transactions.
- The source dataset ends on December 9, 2011, so December 2011 represents an incomplete month and should not be compared with complete months without accounting for that limitation.
- The cleaned CSV is not committed to Git because it is approximately 49 MB and can be regenerated locally.
- Database credentials and other secrets should remain outside version control.

## Current Status

**Implemented**
- Retail data cleaning and processing
- PostgreSQL database integration
- SQL-based analytics
- Five FastAPI endpoints
- Automated API tests

**Potential next steps**
- Add customer-level analytics
- Expand analytical queries and validation
- Containerize the application with Docker
- Add CI workflows and deployment
- Add a dashboard to visualize business metrics

These are future enhancements, not currently claimed as implemented.

## Author

**Athel**
B.Tech CSE (Hons.) — Data Science & Data Engineering
Lovely Professional University

OpsLens is an educational and portfolio project built using publicly available retail transaction data.

---

*OpsLens — From transactions to business insights.*
