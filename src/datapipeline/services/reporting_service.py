"""
reporting_service.py — Orchestrates reporting queries and exports results.
"""

from pathlib import Path

from datapipeline.database.queries import (
    export_results_to_json,
    revenue_by_country,
    revenue_by_product,
    top_3_products,
)
from datapipeline.logging_config import get_logger

logger = get_logger(__name__)

OUTPUT_DIR = Path(__file__).resolve().parents[4] / "data" / "output"

REPORT_HANDLERS = {
    "country": revenue_by_country,
    "product": revenue_by_product,
    "top3": top_3_products,
}


def generate_report(report_type: str) -> list[dict]:
    """
    Execute a named report and save results to JSON.

    Args:
        report_type: one of 'country', 'product', 'top3'

    Returns:
        List of result dicts
    """
    if report_type not in REPORT_HANDLERS:
        raise ValueError(
            f"Unknown report type '{report_type}'. "
            f"Choose from: {list(REPORT_HANDLERS.keys())}"
        )

    logger.info(f"Generating report: {report_type}")
    data = REPORT_HANDLERS[report_type]()

    output_path = OUTPUT_DIR / f"report_{report_type}.json"
    export_results_to_json(data, str(output_path))

    logger.info(f"Report '{report_type}' saved to '{output_path.name}'")
    return data
