import json
import sqlite3
from pathlib import Path
from typing import Any


DATABASE_PATH = Path(__file__).parent / "experiments.db"


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS experiments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                provider TEXT NOT NULL,
                model TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                synthetic_history TEXT NOT NULL,
                inferred_profile TEXT NOT NULL,
                noise_topics TEXT NOT NULL,
                daily_plan TEXT NOT NULL,
                model_results TEXT NOT NULL DEFAULT '[]',
                warnings TEXT NOT NULL DEFAULT '[]',
                metrics TEXT NOT NULL
            )
            """
        )
        columns = {
            row["name"] for row in connection.execute("PRAGMA table_info(experiments)").fetchall()
        }
        if "model_results" not in columns:
            connection.execute(
                "ALTER TABLE experiments ADD COLUMN model_results TEXT NOT NULL DEFAULT '[]'"
            )
        if "warnings" not in columns:
            connection.execute(
                "ALTER TABLE experiments ADD COLUMN warnings TEXT NOT NULL DEFAULT '[]'"
            )


def save_experiment(result: dict[str, Any]) -> int:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO experiments (
                name, provider, model, status, created_at, synthetic_history,
                inferred_profile, noise_topics, daily_plan, model_results,
                warnings, metrics
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                result["name"],
                result["provider"],
                result["model"],
                result["status"],
                result["created_at"],
                json.dumps(result["synthetic_history"], ensure_ascii=False),
                json.dumps(result["inferred_profile"], ensure_ascii=False),
                json.dumps(result["noise_topics"], ensure_ascii=False),
                json.dumps(result["daily_plan"], ensure_ascii=False),
                json.dumps(result.get("model_results", []), ensure_ascii=False),
                json.dumps(result.get("warnings", []), ensure_ascii=False),
                json.dumps(result["metrics"], ensure_ascii=False),
            ),
        )
        return int(cursor.lastrowid)


def _decode_row(row: sqlite3.Row) -> dict[str, Any]:
    item = dict(row)
    for key in (
        "synthetic_history", "inferred_profile", "noise_topics", "daily_plan",
        "model_results", "warnings", "metrics",
    ):
        item[key] = json.loads(item.get(key) or "[]")
    metrics = item["metrics"]
    item["baseline_diversity"] = metrics["baseline_diversity"]
    item["simulated_diversity"] = metrics["simulated_diversity"]
    item["diversity_gain"] = metrics["diversity_gain"]
    return item


def list_experiments() -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM experiments ORDER BY id DESC"
        ).fetchall()
    return [_decode_row(row) for row in rows]


def get_experiment(experiment_id: int) -> dict[str, Any] | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM experiments WHERE id = ?", (experiment_id,)
        ).fetchone()
    return _decode_row(row) if row else None


def delete_experiment(experiment_id: int) -> bool:
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM experiments WHERE id = ?", (experiment_id,)
        )
        return cursor.rowcount > 0

