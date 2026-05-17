# SQL Database Integration & ETL Pipeline

An automated data engineering pipeline that extracts raw datasets (CSV), applies cleaning and transformation logic, and loads them into a central **MySQL** database using Python and SQLAlchemy ORM.

> **Note:** This is a simplified portfolio implementation demonstrating core ETL concepts — not a production Spark/Airflow pipeline.

---

## Architecture

```
┌────────────────┐      Extract       ┌────────────────┐      Transform      ┌────────────────┐
│  Raw CSV Data  │ ─────────────────> │   Pandas        │ ──────────────────> │  Cleaned        │
│  (data/*.csv)  │                    │   DataFrame     │                     │  DataFrame      │
└────────────────┘                    └────────────────┘                      └───────┬────────┘
                                                                                      │ Load
                                                                                      v
                                                                              ┌────────────────┐
                                                                              │   MySQL DB      │
                                                                              │ (SQLAlchemy ORM)│
                                                                              └────────────────┘
```

**Pipeline Steps:**
1. **Extract:** Read raw CSV files into a Pandas DataFrame
2. **Transform:** Standardize column names, handle missing values, convert date types, compute derived metrics (`total_revenue`), drop invalid rows, remove duplicates
3. **Load:** Map cleaned data to SQLAlchemy ORM models and bulk-insert into MySQL

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.10+ |
| Data Processing | Pandas |
| ORM | SQLAlchemy 2.0 |
| Database | MySQL 8.0 |
| DB Connector | PyMySQL |
| Configuration | python-dotenv |
| Infrastructure | Docker Compose |

---

## Folder Structure

```
sql-etl-pipeline/
├── docker-compose.yml      # MySQL container
├── requirements.txt
├── .env.example            # Environment config template
├── data/
│   └── raw_sales_data.csv  # Sample raw data with edge cases
├── src/
│   ├── etl_process.py      # Main ETL pipeline (extract → transform → load)
│   └── models.py           # SQLAlchemy ORM model (SalesRecord)
└── tests/
    └── test_etl.py         # Unit tests for extract & transform logic
```

---

## Sample Data

The included `data/raw_sales_data.csv` contains 17 rows with intentional edge cases:
- Missing product names, prices, quantities
- Invalid dates
- Duplicate order IDs
- Null order IDs
- Missing product categories

The transform step handles all of these:

| Before | After |
|--------|-------|
| 17 raw rows | ~13 clean rows |
| Missing prices | Filled with 0.0 |
| Invalid dates | Rows dropped |
| Duplicate ORD002 | Kept first only |
| Null order ID | Row dropped |

---

## Setup & Run

### 1. Start MySQL

```bash
docker-compose up -d
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env if your MySQL credentials differ
```

### 4. Run the Pipeline

```bash
python src/etl_process.py
```

If no CSV file is found, the pipeline generates dummy data for demonstration.

---

## Testing

```bash
python -m unittest tests.test_etl -v
```

10 unit tests cover:
- CSV extraction (valid file and missing file)
- Column name standardization
- Duplicate removal
- Null handling (order IDs, dates, prices)
- Revenue calculation
- Invalid date filtering
- Empty DataFrame handling

---

## Limitations

- This is a simplified single-node ETL pipeline using Pandas, not a distributed system
- Does not use Apache Spark or Airflow — those would be appropriate for large-scale production pipelines
- MySQL is used as the target database; the same pattern applies to PostgreSQL or data warehouses
