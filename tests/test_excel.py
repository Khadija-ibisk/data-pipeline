"""
test_excel.py — Unit tests for excel_reader.py

Tests cover:
- File not found
- Unsupported file type
- Missing required columns
- Valid real file (sales_data.xlsx)
- save_to_json creates file and correct content
"""

import json
from pathlib import Path

import pandas as pd
import pytest

from datapipeline.exceptions import FileIngestionError
from datapipeline.io.excel_reader import read_excel, save_to_json

# Path to the real test fixture
REAL_EXCEL = Path(__file__).resolve().parents[1] / "data" / "input" / "sales_data.xlsx"


# ── File existence ────────────────────────────────────────────────────────────

def test_file_not_found_raises():
    with pytest.raises(FileNotFoundError):
        read_excel("does_not_exist.xlsx")


def test_unsupported_extension_raises(tmp_path):
    bad_file = tmp_path / "data.txt"
    bad_file.write_text("dummy")
    with pytest.raises(FileIngestionError):
        read_excel(str(bad_file))


# ── Column validation ─────────────────────────────────────────────────────────

def test_missing_columns_raises(tmp_path):
    df = pd.DataFrame({"order_id": [1], "customer_name": ["Alice"]})
    file = tmp_path / "bad.xlsx"
    df.to_excel(file, index=False)
    with pytest.raises(FileIngestionError, match="Missing required columns"):
        read_excel(str(file))


# ── Valid file ────────────────────────────────────────────────────────────────

@pytest.mark.skipif(not REAL_EXCEL.exists(), reason="sales_data.xlsx not present")
def test_real_excel_loads_successfully():
    orders, invalid = read_excel(str(REAL_EXCEL))
    assert isinstance(orders, list)
    assert len(orders) > 0
    assert invalid == 0


@pytest.mark.skipif(not REAL_EXCEL.exists(), reason="sales_data.xlsx not present")
def test_real_excel_order_has_required_keys():
    orders, _ = read_excel(str(REAL_EXCEL))
    required = {"order_id", "customer_name", "country", "product", "quantity", "price"}
    for order in orders:
        assert required.issubset(order.keys())


# ── save_to_json ──────────────────────────────────────────────────────────────

def test_save_to_json_creates_file(tmp_path):
    data = [{"order_id": 1, "product": "Laptop"}]
    out = tmp_path / "output" / "test.json"
    save_to_json(data, str(out))
    assert out.exists()


def test_save_to_json_content_is_correct(tmp_path):
    data = [{"order_id": 42, "product": "Mouse"}]
    out = tmp_path / "test.json"
    save_to_json(data, str(out))
    loaded = json.loads(out.read_text(encoding="utf-8"))
    assert loaded[0]["order_id"] == 42
    assert loaded[0]["product"] == "Mouse"


# ── Invalid rows skipped ──────────────────────────────────────────────────────

def test_invalid_rows_are_counted(tmp_path):
    df = pd.DataFrame({
        "order_id": [1, 2],
        "customer_name": ["Alice", "Bob"],
        "country": ["France", "Morocco"],
        "product": ["Laptop", "Mouse"],
        "quantity": [2, -1],   # -1 is invalid
        "price": [1200.0, 25.0],
    })
    file = tmp_path / "mixed.xlsx"
    df.to_excel(file, index=False)
    orders, invalid = read_excel(str(file))
    assert len(orders) == 1
    assert invalid == 1
