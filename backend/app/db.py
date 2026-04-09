import json
import os
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, Connection

load_dotenv(Path(__file__).resolve().parents[2] / ".env")
load_dotenv(Path(__file__).resolve().parents[2] / ".env.example")

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
if not DATABASE_URL:
    DB_PATH = Path(__file__).resolve().parent / "data" / "advisor.db"
    DATABASE_URL = f"sqlite:///{DB_PATH}"

ENGINE: Engine = create_engine(DATABASE_URL, future=True)


def get_conn() -> Connection:
    return ENGINE.connect()


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS products (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    category TEXT NOT NULL,
                    platform TEXT NOT NULL,
                    price DOUBLE PRECISION NOT NULL,
                    rating DOUBLE PRECISION NOT NULL,
                    specs_json TEXT NOT NULL,
                    review_excerpt TEXT,
                    url TEXT,
                    image_url TEXT,
                    raw_json TEXT,
                    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS query_logs (
                    id SERIAL PRIMARY KEY,
                    query_text TEXT NOT NULL,
                    category TEXT,
                    budget DOUBLE PRECISION,
                    candidate_count INTEGER NOT NULL,
                    returned_count INTEGER NOT NULL,
                    latency_ms DOUBLE PRECISION NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        )
        conn.commit()


def fetch_products() -> List[Dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(text("SELECT * FROM products")).fetchall()
        result = []
        for row in rows:
            item = dict(row._mapping)
            if item.get("specs_json"):
                try:
                    item["specs"] = json.loads(item["specs_json"])
                except Exception:
                    item["specs"] = {}
            else:
                item["specs"] = {}
            result.append(item)
        return result
