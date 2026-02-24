"""
queries.py — All SQL queries for reporting.

Functions:
    revenue_by_country()  → list of {country, revenue}
    revenue_by_product()  → list of {product, revenue}
    top_3_products()      → top 3 products by revenue
"""

import json
from pathlib import Path

from datapipeline.database.connection import get_connection
from datapipeline.exceptions import QueryExecutionError
from datapipeline.logging_config import get_logger

logger = get_logger(__name__)


def _run_query(sql: str, label: str) -> list[dict]:
    """Internal helper: run a SELECT and return rows as list of dicts."""
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        col_names = [desc[0] for desc in cur.description]
        result = [dict(zip(col_names, row)) for row in rows]
        # Convert Decimal → float for JSON serialisation
        for record in result:
            for k, v in record.items():
                try:
                    record[k] = float(v)
                except (TypeError, ValueError):
                    pass
        logger.info(f"Query '{label}' returned {len(result)} rows")
        return result
    except Exception as exc:
        logger.error(f"Query '{label}' failed: {exc}")
        raise QueryExecutionError(f"Failed to execute '{label}': {exc}") from exc
    finally:
        if conn:
            conn.close()


def revenue_by_country() -> list[dict]:
    """Total revenue per country (quantity × price), descending."""
    sql = """
        SELECT c.country, SUM(o.quantity * o.price) AS revenue
        FROM orders o
        JOIN customers c ON o.customer_id = c.id
        GROUP BY c.country
        ORDER BY revenue DESC;
    """
    return _run_query(sql, "revenue_by_country")


def revenue_by_product() -> list[dict]:
    """Total revenue per product (quantity × price), descending."""
    sql = """
        SELECT product, SUM(quantity * price) AS revenue
        FROM orders
        GROUP BY product
        ORDER BY revenue DESC;
    """
    return _run_query(sql, "revenue_by_product")


def top_3_products() -> list[dict]:
    """Top 3 products by total revenue."""
    sql = """
        SELECT product, SUM(quantity * price) AS revenue
        FROM orders
        GROUP BY product
        ORDER BY revenue DESC
        LIMIT 3;
    """
    return _run_query(sql, "top_3_products")


def export_results_to_json(data: list[dict], output_path: str) -> None:
    """Save query results to a JSON file."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    logger.info(f"Results exported to '{out}'")
