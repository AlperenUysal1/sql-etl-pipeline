# SQL Database Integration & ETL Pipeline

This repository contains an automated Data Engineering pipeline that unifies, cleans, and transforms disparate datasets (CSV/JSON/Excel) and loads them into a central MySQL database.

## System Architecture

1. **Extraction:** Python processes ingest raw datasets from various local files, standardizing inputs.
2. **Transformation:** Using `Pandas`, the data is cleansed. Key steps include handling missing records, standardizing string encodings, dealing with date conversions, removing duplicates, and inferring correct data types.
3. **Loading:** The cleansed data is structured into an Object-Relational Mapping (ORM) and bulk-inserted into the **MySQL** central database using `SQLAlchemy`.

## Technologies

- **Python 3.10+**
- **Pandas:** For vectorized, in-memory data processing.
- **SQLAlchemy:** As the ORM tool for robust database modeling and operations.
- **PyMySQL:** The modern Python connector for MySQL.
- **Docker & Docker Compose:** Containerization for a repeatable local MySQL environment.

## Usage

1. **Start the database:**
   ```bash
   docker-compose up -d
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Set your environment variables** by renaming `.env.example` to `.env`.
4. **Run the pipeline:**
   ```bash
   python src/etl_process.py
   ```
