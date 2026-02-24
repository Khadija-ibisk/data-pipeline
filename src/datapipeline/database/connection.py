"""
connection.py — PostgreSQL connection factory.
Uses psycopg2 with settings loaded from config.py.
Connection errors are caught, logged, and re-raised as DatabaseConnectionError.
"""

import psycopg2
from psycopg2.extensions import connection as PgConnection

from datapipeline.config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME
from datapipeline.exceptions import DatabaseConnectionError
from datapipeline.logging_config import get_logger

logger = get_logger(__name__)


def get_connection() -> PgConnection:
    """
    Open and return a new psycopg2 connection.

    Raises:
        DatabaseConnectionError: if the connection cannot be established.
    """
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=int(DB_PORT),
            user=DB_USER,
            password=DB_PASSWORD,
            dbname=DB_NAME,
            connect_timeout=10,
        )
        logger.info(f"Connected to PostgreSQL — {DB_HOST}:{DB_PORT}/{DB_NAME}")
        return conn
    except psycopg2.OperationalError as exc:
        logger.error(f"Database connection failed: {exc}")
        raise DatabaseConnectionError(f"Cannot connect to database: {exc}") from exc
