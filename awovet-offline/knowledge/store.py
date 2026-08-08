"""
AwoVet Offline — Knowledge base storage (SQLite).

Stores the cited knowledge documents in SQLite so the retrieval layer,
the case database, and future sync logic all speak the same storage
format. Loading is idempotent — safe to call on every app startup.
"""

import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).parent / "knowledge.db"


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS knowledge_documents (
            id TEXT PRIMARY KEY,
            species TEXT NOT NULL,     -- JSON list, e.g. '["cattle","goat"]'
            topic TEXT NOT NULL,
            text TEXT NOT NULL,
            source TEXT NOT NULL
        )
        """
    )
    conn.commit()


def load_documents(conn: sqlite3.Connection, documents: list[dict]) -> int:
    """Insert or replace documents. Returns count loaded."""
    init_schema(conn)
    for doc in documents:
        conn.execute(
            """
            INSERT OR REPLACE INTO knowledge_documents (id, species, topic, text, source)
            VALUES (?, ?, ?, ?, ?)
            """,
            (doc["id"], json.dumps(doc["species"]), doc["topic"], doc["text"], doc["source"]),
        )
    conn.commit()
    return len(documents)


def fetch_all_documents(conn: sqlite3.Connection) -> list[dict]:
    init_schema(conn)
    rows = conn.execute("SELECT * FROM knowledge_documents").fetchall()
    return [
        {
            "id": r["id"],
            "species": json.loads(r["species"]),
            "topic": r["topic"],
            "text": r["text"],
            "source": r["source"],
        }
        for r in rows
    ]


def seed_if_empty(conn: sqlite3.Connection) -> int:
    """Load the starter knowledge base only if the table is currently empty."""
    init_schema(conn)
    count = conn.execute("SELECT COUNT(*) AS c FROM knowledge_documents").fetchone()["c"]
    if count == 0:
        from knowledge.seed_documents import KNOWLEDGE_BASE
        return load_documents(conn, KNOWLEDGE_BASE)
    return count
