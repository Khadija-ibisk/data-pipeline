"""
ingestion_service.py — Orchestrates the full ingestion workflow.

Given a file path, it:
1. Detects the file type (.xlsx, .csv, .json)
2. Calls the appropriate reader
3. Saves validated data to data/output/
4. Logs an ingestion summary
"""

from pathlib import Path

from datapipeline.exceptions import FileIngestionError
from datapipeline.io.csv_reader import read_csv
from datapipeline.io.excel_reader import read_excel, save_to_json
from datapipeline.io.json_reader import read_json
from datapipeline.logging_config import get_logger

logger = get_logger(__name__)

OUTPUT_DIR = Path(__file__).resolve().parents[4] / "data" / "output"


def ingest_file(file_path: str) -> dict:
    """
    Run the full ingestion pipeline for a given file.

    Returns a summary dict:
        {file, total_valid, total_invalid, output_path}
    """
    path = Path(file_path)
    suffix = path.suffix.lower()

    logger.info(f"Starting ingestion for: {path.name}")

    if suffix in (".xlsx", ".xls"):
        valid_orders, invalid_count = read_excel(file_path)
    elif suffix == ".csv":
        valid_orders, invalid_count = read_csv(file_path)
    elif suffix == ".json":
        valid_orders, invalid_count = read_json(file_path)
    else:
        raise FileIngestionError(f"Unsupported file type: {suffix}")

    output_path = OUTPUT_DIR / f"{path.stem}_validated.json"
    save_to_json(valid_orders, str(output_path))

    summary = {
        "file": path.name,
        "total_valid": len(valid_orders),
        "total_invalid": invalid_count,
        "output_path": str(output_path),
    }

    logger.info(
        f"Ingestion done — valid: {summary['total_valid']}, "
        f"invalid: {summary['total_invalid']}, output: {output_path.name}"
    )
    return summary
