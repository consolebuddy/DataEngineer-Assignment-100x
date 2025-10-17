# Data Engineering Assessment

Welcome!  
This exercise evaluates your core **data-engineering** skills:

| Competency | Focus                                                         |
| ---------- | ------------------------------------------------------------- |
| SQL        | relational modelling, normalisation, DDL/DML scripting        |
| Python ETL | data ingestion, cleaning, transformation, & loading (ELT/ETL) |

---

## 0 Prerequisites & Setup

> **Allowed technologies**

- **Python ≥ 3.8** – all ETL / data-processing code
- **MySQL 8** – the target relational database
- **Lightweight helper libraries only** (e.g. `pandas`, `mysql-connector-python`).  
  List every dependency in **`requirements.txt`** and justify anything unusual.
- **No ORMs / auto-migration tools** – write plain SQL by hand.

---

## 1 Clone the skeleton repo

```
git clone https://github.com/100x-Home-LLC/data_engineer_assessment.git
```

✏️ Note: Rename the repo after cloning and add your full name.

**Start the MySQL database in Docker:**

```
docker-compose -f docker-compose.initial.yml up --build -d
```

- Database is available on `localhost:3306`
- Credentials/configuration are in the Docker Compose file
- **Do not change** database name or credentials

For MySQL Docker image reference:
[MySQL Docker Hub](https://hub.docker.com/_/mysql)

---

### Problem

- You are provided with a raw JSON file containing property records is located in data/
- Each row relates to a property. Each row mixes many unrelated attributes (property details, HOA data, rehab estimates, valuations, etc.).
- There are multiple Columns related to this property.
- The database is not normalized and lacks relational structure.
- Use the supplied Field Config.xlsx (in data/) to understand business semantics.

### Task

- **Normalize the data:**

  - Develop a Python ETL script to read, clean, transform, and load data into your normalized MySQL tables.
  - Refer the field config document for the relation of business logic
  - Use primary keys and foreign keys to properly capture relationships

- **Deliverable:**
  - Write necessary python and sql scripts
  - Place your scripts in `sql/` and `scripts/`
  - The scripts should take the initial json to your final, normalized schema when executed
  - Clearly document how to run your script, dependencies, and how it integrates with your database.

**Tech Stack:**

- Python (include a `requirements.txt`)
  Use **MySQL** and SQL for all database work
- You may use any CLI or GUI for development, but the final changes must be submitted as python/ SQL scripts
- **Do not** use ORM migrations—write all SQL by hand

---

## Submission Guidelines

- Edit the section to the bottom of this README with your solutions and instructions for each section at the bottom.
- Place all scripts/code in their respective folders (`sql/`, `scripts/`, etc.)
- Ensure all steps are fully **reproducible** using your documentation
- Create a new private repo and invite the reviewer https://github.com/mantreshjain

---

**Good luck! We look forward to your submission.**

## Solutions and Instructions (Filed by Candidate)

# Database Design and ETL Documentation

## 1. Database Design and Schema Decisions

### 1.1 Goals
- Normalize raw JSON property data into relational MySQL tables.
- Separate 1:N relationships (Valuation, HOA, Rehab arrays) into child tables.
- Preserve scalar fields in the `property` table.
- Enforce integrity using primary keys and foreign keys.
- Avoid ORMs; use hand-written SQL DDL in `sql/001_schema.sql`.

### 1.2 Schema Overview

| Table      | Purpose |
|-----------|--------|
| `property` | Core property master record (one row per property) |
| `leads` | Stores review status, broker and reviewer info linked to property |
| `taxes` | Stores tax amount linked to property |
| `valuation` | Child table for 1:N valuation metrics per property |
| `hoa` | Child table for HOA flags/amounts per property |
| `rehab` | Child table for rehab cost flags and numeric estimates per property |

### 1.3 Relationships
- `leads.property_id → property.id`
- `taxes.property_id → property.id`
- `valuation.property_id → property.id`
- `hoa.property_id → property.id`
- `rehab.property_id → property.id`
- All foreign keys enforced with `ON DELETE CASCADE`.

### 1.4 Indexing Strategy
- Indexed `(city, state, zip)` on property to optimize location queries.
- Indexed `most_recent_status` on leads to optimize pipeline reporting.
- Indexes created conditionally using `information_schema` to be idempotent.

---

## 2. How to Run and Test

### 2.1 Environment Variables Required

```bash
export MYSQL_HOST=127.0.0.1
export MYSQL_PORT=3306
export MYSQL_DATABASE=home_db
export MYSQL_USER=root          # use root for --init_schema
export MYSQL_PASSWORD=your_root_password

# Optional (has defaults)
export INPUT_JSON=/mnt/data/fake_property_data.json
export FIELD_CONFIG="/mnt/data/Field Config.xlsx"
```

### 2.2 Install Python Dependencies

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2.3 Initialize Schema and Load

```bash
python scripts/etl.py --init_schema
```

After initial run, switch to application user:

```bash
export MYSQL_USER=db_user
export MYSQL_PASSWORD=6equj5_db_user
python scripts/etl.py
```

### 2.4 Validate Load in MySQL

```sql
USE home_db;
SELECT COUNT(*) FROM property;
SELECT COUNT(*) FROM valuation;
SELECT COUNT(*) FROM hoa;
SELECT COUNT(*) FROM rehab;
```

---

## 3. ETL Logic and Design

### 3.1 ETL Approach
- Reads JSON using Python.
- Parses `Field Config.xlsx` to validate mapping of fields to tables.
- Cleans numeric fields (`"5649 sqft"` → `5649`).
- Parses nested arrays (`Valuation`, `HOA`, `Rehab`) and inserts into child tables.
- Commits transaction after inserting all property and related records.
- Safe to re-run but inserts new rows unless using upsert logic (optional future enhancement).

### 3.2 ETL Entry Point

```bash
python scripts/etl.py
```

### 3.3 Key Functions
- `insert_property()` — inserts into base table and returns new property_id.
- `insert_leads()` / `insert_taxes()` — inserts scalar child records.
- `insert_valuation()` / `insert_hoa()` / `insert_rehab()` — iterates nested arrays.

---

## 4. Requirements

### 4.1 Python Libraries

```
pandas
mysql-connector-python
openpyxl
python-dotenv (optional convenience)
```

### 4.2 MySQL 8 with InnoDB engine enabled

---

## 5. Notes & Extensions
- To make ETL idempotent, add a unique business key (e.g., `property_uid`) and change inserts into upserts.
- Can add `.env` for automatic environment loading.
- GUI like Adminer or TablePlus can be optionally added to `docker-compose` for table browsing.

---



