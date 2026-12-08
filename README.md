# Multi-Partner Inventory Sync Service

A modular Python and PostgreSQL ingestion pipeline that normalizes heterogeneous merchant catalog feeds (CSV, nested JSON, and REST API) into a unified database schema with idempotent upserts, API retry handling, and data-quality rejection auditing.

## Key Features

* **Multi-Format Partner Adapters:**
  * **Shop A (`adapters/shop_a.py`):** Parses flat CSV feeds and normalizes availability flags.
  * **Shop B (`adapters/shop_b.py`):** Flattens nested JSON payloads, converts prices from paise to INR, and maps `available` to `in_stock`.
  * **Shop C (`adapters/shop_c.py`):** Pulls live product data from a REST API (`fakestoreapi.com`) with 5-second request timeouts and exponential backoff retries (`1s -> 2s`) for HTTP `429` and `5xx` errors.
* **Fault Isolation:** If the external API fails after all retries, local partner feeds still sync cleanly to PostgreSQL.
* **Idempotent PostgreSQL Upserts:** Enforces `UNIQUE (shop, id)` with `ON CONFLICT DO UPDATE` so re-runs update `name`, `price`, `in_stock`, and `updated_at` in place without creating duplicates.
* **Data Quality Auditing:** Isolates invalid rows (missing IDs, non-numeric prices, or prices `<= 0`) into a `rejects` table with failure reasons and timestamps instead of dropping them silently or crashing the pipeline.
* **Automated Unit Tests:** Includes 5 `pytest` tests covering parsing, validation rules, and mocked HTTP `429` retry behavior for fast offline execution.

## Project Structure

```text
multi-partner-inventory-sync/
├── adapters/
│   ├── shop_a.py          # CSV adapter
│   ├── shop_b.py          # Nested JSON adapter (paise to INR)
│   └── shop_c.py          # REST API adapter with timeouts & backoff retries
├── data/
│   ├── shop_a.csv         # Sample CSV catalog feed
│   └── shop_b.json        # Sample nested JSON catalog feed
├── tests/
│   └── adapters_test.py   # Pytest suite with mocked API retries
├── db.py                  # PostgreSQL schema creation, upserts, and rejects audit
├── main.py                # Pipeline entry point
├── requirements.txt
├── .env.example
└── .gitignore
```

## Setup & Usage

### Prerequisites
* Python 3.10+
* PostgreSQL running locally with a target database created (e.g., `catalog`)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and update it with your local PostgreSQL connection string:
```text
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/catalog
```

### 3. Run the Ingestion Pipeline
```bash
python main.py
```

Expected output (running it twice keeps the database count unchanged at 25):
```text
Items in database: 25
Rejected in this run: 6
```

### 4. Run Unit Tests
```bash
python -m pytest -v
```

## Database Schema

* **`items`:** Stores normalized catalog entries (`shop`, `id`, `name`, `price`, `in_stock`, `updated_at`) with a composite uniqueness constraint on `(shop, id)` and `CHECK (price > 0)`.
* **`rejects`:** Logs quarantined records (`shop`, `id`, `name`, `reason`, `rejected_at`) with `ON CONFLICT DO NOTHING` to prevent duplicate rejection alerts across re-runs.