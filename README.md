# Restaurant Data Analyst Chatbot (POC)

Proof-of-concept for a single-tenant, local "NL → SQL → Answer" analytics app for restaurant POS exports. This repository currently implements **Phase 1–2** (project scaffold + CSV upload, validation, and ingestion into Postgres). LLM integration and UI will follow in later phases.

## Repo Structure

```
backend/        # FastAPI service + SQLAlchemy models
frontend/       # Placeholder for future UI
sample_data/    # Example CSVs for quick demo
```

## Requirements

- Docker + Docker Compose

## Setup & Run (Phase 1–2)

```bash
docker compose up --build
```

The API will be available at `http://localhost:8000`.

### Health Check

```bash
curl http://localhost:8000/health
```

### Upload Sales CSV

```bash
curl -X POST "http://localhost:8000/upload/sales" \
  -F "file=@sample_data/sales_transactions_sample.csv"
```

#### Optional column mapping

If your CSV headers differ, pass a JSON mapping where keys are the required column names and values are the CSV headers:

```bash
curl -X POST "http://localhost:8000/upload/sales" \
  -F "file=@path/to/your.csv" \
  -F 'column_mapping={"order_id":"Order ID","order_datetime":"Order Date","item_name":"Item","quantity":"Qty","item_price":"Price","total_line_amount":"Line Total"}'
```

## Sample CSV Format

`sales_transactions` expects these required columns:
- `order_id`
- `order_datetime`
- `item_name`
- `quantity`
- `item_price`
- `total_line_amount`

Optional columns:
- `category`
- `payment_type`
- `discount_amount`
- `tax_amount`

See `sample_data/sales_transactions_sample.csv` for a working example.

## Next Steps (Phase 3+)

- Chat endpoint with hard-coded SQL templates for the Top 10 questions
- LLM-powered SQL generation + guardrails
- UI chat experience with SQL trace + data freshness
