from __future__ import annotations

import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = Path("evalforge.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sample_id TEXT NOT NULL,
            reviewer TEXT NOT NULL,
            factual_accuracy INTEGER NOT NULL,
            relevance INTEGER NOT NULL,
            completeness INTEGER NOT NULL,
            grammar INTEGER NOT NULL,
            instruction_following INTEGER NOT NULL,
            decision TEXT NOT NULL,
            automated_score REAL,
            automated_decision TEXT,
            automated_reason TEXT,
            issue_tags TEXT,
            has_unsupported_claim INTEGER NOT NULL DEFAULT 0,
            evidence_note TEXT,
            rationale TEXT NOT NULL,
            evaluated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pairwise_evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sample_id TEXT NOT NULL,
            reviewer TEXT NOT NULL,
            preference TEXT NOT NULL,
            rationale TEXT NOT NULL,
            evaluated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    existing_columns = {
        row[1] for row in conn.execute("PRAGMA table_info(evaluations)")
    }

    new_columns = {
        "automated_score": "REAL",
        "automated_decision": "TEXT",
        "automated_reason": "TEXT",
    }

    for column, column_type in new_columns.items():
        if column not in existing_columns:
            conn.execute(
                f"ALTER TABLE evaluations ADD COLUMN {column} {column_type}"
            )
    existing_columns = {
        row[1] for row in conn.execute("PRAGMA table_info(evaluations)")
    }

    new_columns = {
        "automated_score": "REAL",
        "automated_decision": "TEXT",
        "automated_reason": "TEXT",
    }

    for column, column_type in new_columns.items():
        if column not in existing_columns:
            conn.execute(
                f"ALTER TABLE evaluations ADD COLUMN {column} {column_type}"
            )
    conn.commit()
    return conn


def save_evaluation(data: dict):
    conn = get_connection()

    columns = [
        "sample_id", "reviewer", "factual_accuracy", "relevance",
        "completeness", "grammar", "instruction_following", "decision",
        "automated_score", "automated_decision", "automated_reason",
        "issue_tags", "has_unsupported_claim", "evidence_note", "rationale"
    ]

    values = [
        int(data.get("has_unsupported_claim", False))
        if c == "has_unsupported_claim"
        else data.get(c)
        for c in columns
    ]

    placeholders = ",".join(["?"] * len(columns))

    conn.execute(
        f"INSERT INTO evaluations ({','.join(columns)}) VALUES ({placeholders})",
        values
    )

    conn.commit()
    conn.close()

def save_pairwise(data: dict):
    conn = get_connection()

    conn.execute(
        """INSERT INTO pairwise_evaluations
        (sample_id, reviewer, preference, rationale)
        VALUES (?, ?, ?, ?)""",
        (
            data["sample_id"],
            data["reviewer"],
            data["preference"],
            data["rationale"]
        )
    )

    conn.commit()
    conn.close()


def load_evaluations() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM evaluations ORDER BY evaluated_at DESC", conn)
    conn.close()
    if "has_unsupported_claim" in df:
        df["has_unsupported_claim"] = df["has_unsupported_claim"].astype(bool)
    return df

def load_pairwise() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM pairwise_evaluations ORDER BY evaluated_at DESC", conn)
    conn.close()
    return df
