"""
test_database.py — Unit tests for database queries using mocks.

We mock psycopg2 so tests run without a real PostgreSQL connection.
Tests cover:
- revenue_by_country returns correct structure
- revenue_by_product returns correct structure
- top_3_products returns at most 3 rows
- connection failure raises DatabaseConnectionError
- export_results_to_json writes correct file
"""

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from datapipeline.exceptions import DatabaseConnectionError, QueryExecutionError


# ── Helpers ───────────────────────────────────────────────────────────────────

def make_mock_connection(rows, col_names):
    """Build a mock psycopg2 connection that returns given rows."""
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = rows
    mock_cursor.description = [(name,) for name in col_names]

    mock_conn = MagicMock()
    mock_conn.cursor.return_value = mock_cursor
    return mock_conn


# ── revenue_by_country ────────────────────────────────────────────────────────

@patch("datapipeline.database.queries.get_connection")
def test_revenue_by_country_returns_list(mock_get_conn):
    mock_get_conn.return_value = make_mock_connection(
        rows=[("France", 3900), ("Morocco", 830)],
        col_names=["country", "revenue"],
    )
    from datapipeline.database.queries import revenue_by_country
    result = revenue_by_country()
    assert isinstance(result, list)
    assert len(result) == 2
    assert result[0]["country"] == "France"


@patch("datapipeline.database.queries.get_connection")
def test_revenue_by_country_has_correct_keys(mock_get_conn):
    mock_get_conn.return_value = make_mock_connection(
        rows=[("USA", 900)],
        col_names=["country", "revenue"],
    )
    from datapipeline.database.queries import revenue_by_country
    result = revenue_by_country()
    assert "country" in result[0]
    assert "revenue" in result[0]


# ── revenue_by_product ────────────────────────────────────────────────────────

@patch("datapipeline.database.queries.get_connection")
def test_revenue_by_product_returns_list(mock_get_conn):
    mock_get_conn.return_value = make_mock_connection(
        rows=[("Laptop", 3900), ("Monitor", 1480), ("Mouse", 250)],
        col_names=["product", "revenue"],
    )
    from datapipeline.database.queries import revenue_by_product
    result = revenue_by_product()
    assert isinstance(result, list)
    assert result[0]["product"] == "Laptop"


# ── top_3_products ────────────────────────────────────────────────────────────

@patch("datapipeline.database.queries.get_connection")
def test_top_3_products_returns_at_most_3(mock_get_conn):
    mock_get_conn.return_value = make_mock_connection(
        rows=[("Laptop", 3900), ("Monitor", 1480), ("Keyboard", 350)],
        col_names=["product", "revenue"],
    )
    from datapipeline.database.queries import top_3_products
    result = top_3_products()
    assert len(result) <= 3


# ── Connection failure ────────────────────────────────────────────────────────

@patch("datapipeline.database.queries.get_connection")
def test_connection_failure_raises_query_error(mock_get_conn):
    mock_get_conn.side_effect = DatabaseConnectionError("Cannot connect")
    from datapipeline.database.queries import revenue_by_country
    with pytest.raises((DatabaseConnectionError, QueryExecutionError)):
        revenue_by_country()


# ── export_results_to_json ────────────────────────────────────────────────────

def test_export_results_to_json(tmp_path):
    from datapipeline.database.queries import export_results_to_json
    data = [{"country": "France", "revenue": 3900.0}]
    out = tmp_path / "result.json"
    export_results_to_json(data, str(out))
    assert out.exists()
    loaded = json.loads(out.read_text())
    assert loaded[0]["country"] == "France"
