"""
json_reader.py — Loads and validates a JSON sales file.
Expects a JSON array of objects matching the SalesOrder schema.
"""

import json
from pathlib import Path
from typing import Tuple

from pydantic import ValidationError

from datapipeline.exceptions import FileIngestionError
from datapipeline.logging_config import get_logger
from datapipeline.models import SalesOrder

logger = get_logger(__name__)


def read_json(file_path: str) -> Tuple[list[dict], int]:
    """Load and validate a JSON file. Returns (valid_orders, invalid_count)."""
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"JSON file not found: {file_path}")

    try:
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
    except json.JSONDecodeError as exc:
        raise FileIngestionError(f"Invalid JSON: {exc}") from exc

    if not isinstance(raw, list):
        raise FileIngestionError("JSON file must contain a top-level array")

    valid_orders: list[dict] = []
    invalid_count = 0

    for idx, item in enumerate(raw):
        try:
            order = SalesOrder(**item)
            valid_orders.append(order.model_dump())
        except ValidationError as exc:
            invalid_count += 1
            logger.error(f"Item {idx} validation failed: {exc.errors()}")

    logger.info(f"JSON — valid: {len(valid_orders)}, invalid: {invalid_count}")
    return valid_orders, invalid_count
