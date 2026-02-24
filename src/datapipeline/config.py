"""
config.py — Loads environment variables from .env file.
All database settings are centralized here.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root (works wherever the script is run from)
env_path = Path(__file__).resolve().parents[3] / ".env"
load_dotenv(dotenv_path=env_path)

DB_HOST: str = os.getenv("DB_HOST", "localhost")
DB_PORT: str = os.getenv("DB_PORT", "5432")
DB_USER: str = os.getenv("DB_USER", "admin")
DB_PASSWORD: str = os.getenv("DB_PASSWORD", "admin123")
DB_NAME: str = os.getenv("DB_NAME", "salesdb")
