"""
csv_reader.py — Loads and validates a CSV sales file.
Follows the same contract as excel_reader.py.
"""

import csv
import json
from pathlib import Path
from typing import Tuple

from pydantic import ValidationError

from datapipeline.exceptions import FileIngestionError
from datapipeline.logging_config import get_logger
from datapipeline.models import SalesOrder

logger = get_logger(__name__)

REQUIRED_COLUMNS = ["order_id", "customer_name", "country", "product", "quantity", "price"]


def read_csv(file_path: str) -> Tuple[list[dict], int]:
    """Load and validate a CSV file. Returns (valid_orders, invalid_count)."""
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    valid_orders: list[dict] = []
    invalid_count = 0

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise FileIngestionError(f"Missing required columns: {missing}")

        for idx, row in enumerate(reader):
            try:
                # Cast numeric fields
                row["order_id"] = int(row["order_id"])
                row["quantity"] = int(row["quantity"])
                row["price"] = float(row["price"])
                order = SalesOrder(**{k: row[k] for k in REQUIRED_COLUMNS})
                valid_orders.append(order.model_dump())
            except (ValidationError, ValueError, KeyError) as exc:
                invalid_count += 1
                logger.error(f"Row {idx} validation failed: {exc}")

    logger.info(f"CSV — valid: {len(valid_orders)}, invalid: {invalid_count}")
    return valid_orders, invalid_count
