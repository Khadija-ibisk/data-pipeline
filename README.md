# 🗂️ Data Pipeline — AI & Data Advanced Python Lab

A production-ready Python data pipeline that ingests multi-source sales data, validates it with Pydantic, stores it in PostgreSQL, and exposes reporting via a clean CLI.

---

## 🏗️ Architecture

```
Excel / CSV / JSON
       │
       ▼
  io/ readers        ← Load & validate each file type
       │
       ▼
  models.py          ← Pydantic schema validation (SalesOrder)
       │
       ▼
  services/
  ingestion_service  ← Orchestrates ingestion → saves JSON output
  reporting_service  ← Calls DB queries → saves JSON reports
       │
       ▼
  database/
  connection.py      ← psycopg2 connection (env-based config)
  queries.py         ← Revenue by country / product / top 3
       │
       ▼
  cli.py             ← CLI entry point (ingest / report)
```

---

## 🐳 Quick Start with Docker

### 1. Start PostgreSQL

```bash
docker compose up -d
```

This starts a PostgreSQL 15 container and automatically loads `postgres_seed.txt`.

### 2. Verify the database

```bash
docker exec -it datapipeline-postgres psql -U admin -d salesdb -c "SELECT * FROM customers;"
```

---

## 🐍 Python Setup

### 1. Create virtual environment

```bash
python -m venv venv

# Windows (CMD)
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set PYTHONPATH (Windows CMD)

```bash
set PYTHONPATH=src
```

---

## 🚀 Usage

### Ingest an Excel file

```bash
python -m datapipeline ingest --file data/input/sales_data.xlsx
```

### Generate reports

```bash
python -m datapipeline report --type country
python -m datapipeline report --type product
python -m datapipeline report --type top3
```

---

## 🧪 Run Tests

```bash
pytest --cov=src/datapipeline --cov-report=term-missing
```

Target: coverage > 70%

---

## 📁 Project Structure

```
data-pipeline/
├── pyproject.toml
├── requirements.txt
├── docker-compose.yml
├── postgres_seed.txt
├── .env
├── .env.example
├── README.md
├── data/
│   ├── input/          ← Put your source files here
│   └── output/         ← Validated JSON outputs written here
├── logs/
│   └── pipeline.log    ← All pipeline events logged here
├── src/
│   └── datapipeline/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py
│       ├── config.py
│       ├── exceptions.py
│       ├── logging_config.py
│       ├── models.py
│       ├── io/
│       │   ├── excel_reader.py
│       │   ├── csv_reader.py
│       │   └── json_reader.py
│       ├── database/
│       │   ├── connection.py
│       │   └── queries.py
│       └── services/
│           ├── ingestion_service.py
│           └── reporting_service.py
└── tests/
    ├── test_validation.py
    ├── test_excel.py
    └── test_database.py
```

---

## 📊 Database Schema

```sql
customers (id, name, country)
orders    (id, customer_id → customers.id, product, quantity, price)
```

Revenue formula: `quantity × price`

---

## ⚙️ Environment Variables

| Variable | Default | Description |
|---|---|---|
| DB_HOST | localhost | PostgreSQL host |
| DB_PORT | 5432 | PostgreSQL port |
| DB_USER | admin | Database user |
| DB_PASSWORD | admin123 | Database password |
| DB_NAME | salesdb | Database name |

---

## 🔧 Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.11+ | Runtime |
| pandas + openpyxl | Excel/CSV reading |
| Pydantic v2 | Schema validation |
| psycopg2 | PostgreSQL driver |
| python-dotenv | Env config |
| pytest + pytest-cov | Testing & coverage |
| Docker / docker-compose | PostgreSQL container |
