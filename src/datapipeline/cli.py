"""
cli.py — Command-line interface for the data pipeline.

Usage:
    python -m datapipeline ingest --file data/input/sales_data.xlsx
    python -m datapipeline report --type country
    python -m datapipeline report --type product
    python -m datapipeline report --type top3
"""

import argparse
import json
import sys
from pathlib import Path

from datapipeline.exceptions import DatabaseConnectionError, FileIngestionError, PipelineError
from datapipeline.logging_config import get_logger
from datapipeline.services.ingestion_service import ingest_file
from datapipeline.services.reporting_service import generate_report

logger = get_logger(__name__)


def cmd_ingest(args: argparse.Namespace) -> int:
    """Handle the 'ingest' subcommand."""
    file_path = Path(args.file)

    if not file_path.exists():
        print(f"❌ File not found: {file_path}", file=sys.stderr)
        logger.error(f"Ingest failed — file not found: {file_path}")
        return 1

    try:
        summary = ingest_file(str(file_path))
        print(f"✅ Ingestion complete!")
        print(f"   File    : {summary['file']}")
        print(f"   Valid   : {summary['total_valid']} records")
        print(f"   Invalid : {summary['total_invalid']} records")
        print(f"   Output  : {summary['output_path']}")
        return 0
    except (FileIngestionError, FileNotFoundError) as exc:
        print(f"❌ Ingestion error: {exc}", file=sys.stderr)
        logger.error(f"Ingestion failed: {exc}")
        return 1
    except PipelineError as exc:
        print(f"❌ Pipeline error: {exc}", file=sys.stderr)
        logger.error(f"Pipeline error: {exc}")
        return 1


def cmd_report(args: argparse.Namespace) -> int:
    """Handle the 'report' subcommand."""
    try:
        data = generate_report(args.type)
        print(f"\n📊 Report: {args.type.upper()}")
        print(json.dumps(data, indent=2))
        return 0
    except DatabaseConnectionError as exc:
        print(f"❌ Database error: {exc}", file=sys.stderr)
        logger.error(f"Report failed (DB): {exc}")
        return 1
    except ValueError as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1
    except PipelineError as exc:
        print(f"❌ Pipeline error: {exc}", file=sys.stderr)
        logger.error(f"Report failed: {exc}")
        return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="datapipeline",
        description="Sales data pipeline — ingest files and generate reports",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # ── ingest ────────────────────────────────────────────────────────────────
    ingest_parser = subparsers.add_parser("ingest", help="Ingest a sales data file")
    ingest_parser.add_argument(
        "--file", required=True, help="Path to input file (.xlsx, .csv, .json)"
    )

    # ── report ────────────────────────────────────────────────────────────────
    report_parser = subparsers.add_parser("report", help="Generate a sales report")
    report_parser.add_argument(
        "--type",
        required=True,
        choices=["country", "product", "top3"],
        help="Report type: country | product | top3",
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "ingest":
        sys.exit(cmd_ingest(args))
    elif args.command == "report":
        sys.exit(cmd_report(args))


if __name__ == "__main__":
    main()
