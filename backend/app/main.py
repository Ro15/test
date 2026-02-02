import csv
import json
from datetime import datetime
from io import StringIO
from typing import Any

from dateutil import parser as date_parser
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse
from sqlalchemy import insert

from .db import engine
from .models import Base, IngestionLog, SalesTransaction

REQUIRED_COLUMNS = {
    "order_id",
    "order_datetime",
    "item_name",
    "quantity",
    "item_price",
    "total_line_amount",
}

OPTIONAL_COLUMNS = {
    "category",
    "payment_type",
    "discount_amount",
    "tax_amount",
}

ALL_COLUMNS = REQUIRED_COLUMNS | OPTIONAL_COLUMNS

app = FastAPI(title="Restaurant Data Analyst Chatbot (POC)")


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def _normalize_header(value: str) -> str:
    return value.strip().lower().replace(" ", "_")


def _infer_mapping(headers: list[str]) -> dict[str, str]:
    normalized = {_normalize_header(header): header for header in headers}
    mapping = {}
    for required in ALL_COLUMNS:
        if required in normalized:
            mapping[required] = normalized[required]
    return mapping


def _parse_decimal(value: str | None) -> float | None:
    if value is None:
        return None
    cleaned = value.strip()
    if cleaned == "":
        return None
    try:
        return float(cleaned)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid numeric value: {value}")


def _parse_datetime(value: str | None) -> datetime:
    if value is None or value.strip() == "":
        raise HTTPException(status_code=400, detail="order_datetime is required")
    try:
        return date_parser.parse(value)
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=f"Invalid order_datetime: {value}") from exc


@app.post("/upload/sales")
async def upload_sales_csv(
    file: UploadFile = File(...),
    column_mapping: str | None = Form(None),
) -> JSONResponse:
    content = await file.read()
    decoded = content.decode("utf-8")
    reader = csv.DictReader(StringIO(decoded))

    if reader.fieldnames is None:
        raise HTTPException(status_code=400, detail="CSV header row is missing")

    if column_mapping:
        try:
            mapping = json.loads(column_mapping)
        except json.JSONDecodeError as exc:
            raise HTTPException(status_code=400, detail="column_mapping must be valid JSON") from exc
    else:
        mapping = _infer_mapping(reader.fieldnames)

    missing = [column for column in REQUIRED_COLUMNS if column not in mapping]
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required columns: {', '.join(sorted(missing))}",
        )

    records: list[dict[str, Any]] = []
    for row in reader:
        record = {
            "order_id": row.get(mapping["order_id"], "").strip(),
            "order_datetime": _parse_datetime(row.get(mapping["order_datetime"])),
            "item_name": row.get(mapping["item_name"], "").strip(),
            "category": row.get(mapping.get("category", ""), "").strip() or None,
            "quantity": _parse_decimal(row.get(mapping["quantity"])),
            "item_price": _parse_decimal(row.get(mapping["item_price"])),
            "total_line_amount": _parse_decimal(row.get(mapping["total_line_amount"])),
            "payment_type": row.get(mapping.get("payment_type", ""), "").strip() or None,
            "discount_amount": _parse_decimal(row.get(mapping.get("discount_amount", ""))),
            "tax_amount": _parse_decimal(row.get(mapping.get("tax_amount", ""))),
        }

        if not record["order_id"]:
            raise HTTPException(status_code=400, detail="order_id is required")
        if not record["item_name"]:
            raise HTTPException(status_code=400, detail="item_name is required")
        if record["quantity"] is None:
            raise HTTPException(status_code=400, detail="quantity is required")
        if record["item_price"] is None:
            raise HTTPException(status_code=400, detail="item_price is required")
        if record["total_line_amount"] is None:
            raise HTTPException(status_code=400, detail="total_line_amount is required")

        records.append(record)

    if not records:
        raise HTTPException(status_code=400, detail="CSV file contains no data rows")

    with engine.begin() as connection:
        connection.execute(insert(SalesTransaction), records)
        connection.execute(
            insert(IngestionLog),
            {
                "ingestion_time": datetime.utcnow(),
                "filename": file.filename or "unknown",
                "row_count": len(records),
                "table_name": "sales_transactions",
            },
        )

    return JSONResponse(
        {
            "message": "Sales CSV uploaded successfully",
            "rows_ingested": len(records),
            "filename": file.filename,
        }
    )
