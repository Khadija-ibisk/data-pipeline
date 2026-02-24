"""
excel_reader.py — Loads and validates an Excel sales file.

Steps:
1. Check file exists
2. Load with pandas / openpyxl
3. Verify required columns
4. Validate each row with SalesOrder (Pydantic)
5. Return list of validated dicts + count of invalid rows
"""

import json
from pathlib import Path
from typing import Tuple

import pandas as pd
from pydantic import ValidationError

from datapipeline.exceptions import FileIngestionError
from datapipeline.logging_config import get_logger
from datapipeline.models import SalesOrder

logger = get_logger(__name__)

REQUIRED_COLUMNS = ["order_id", "customer_name", "country", "product", "quantity", "price"]


def read_excel(file_path: str) -> Tuple[list[dict], int]:
    """
    Load and validate an Excel file.

    Returns:
        (valid_orders, invalid_count)
        valid_orders: list of validated SalesOrder dicts
        invalid_count: number of rows that failed validation
    """
    path = Path(file_path)

    # ── 1. File existence check ───────────────────────────────────────────────
    if not path.exists():
        raise FileNotFoundError(f"Excel file not found: {file_path}")

    if path.suffix.lower() not in (".xlsx", ".xls"):
        raise FileIngestionError(f"Unsupported file type: {path.suffix}")

    # ── 2. Load file ──────────────────────────────────────────────────────────
    try:
        df = pd.read_excel(path, engine="openpyxl")
    except Exception as exc:
        raise FileIngestionError(f"Failed to read Excel file: {exc}") from exc

    logger.info(f"Loaded {len(df)} rows from '{path.name}'")

    # ── 3. Column check ───────────────────────────────────────────────────────
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise FileIngestionError(f"Missing required columns: {missing_cols}")

    # ── 4. Row-level validation ───────────────────────────────────────────────
    valid_orders: list[dict] = []
    invalid_count = 0

    for idx, row in df.iterrows():
        row_data = row[REQUIRED_COLUMNS].to_dict()
        try:
            order = SalesOrder(**row_data)
            valid_orders.append(order.model_dump())
        except ValidationError as exc:
            invalid_count += 1
            logger.error(f"Row {idx} validation failed: {exc.errors()}")

    logger.info(
        f"Validation complete — valid: {len(valid_orders)}, invalid: {invalid_count}"
    )
    return valid_orders, invalid_count


def save_to_json(data: list[dict], output_path: str) -> None:
    """Serialize a list of dicts to a JSON file."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    logger.info(f"Saved {len(data)} records to '{out}'")
