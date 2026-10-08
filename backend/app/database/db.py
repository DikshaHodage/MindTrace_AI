"""SQLite history store (standard library only)."""

from __future__ import annotations

import json
import re
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator, Optional

from app.utils.config import DB_PATH

_db_path: Path = DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    preview TEXT NOT NULL,
    risk_score INTEGER NOT NULL,
    risk_level TEXT NOT NULL,
    techniques TEXT NOT NULL,
    intent TEXT NOT NULL,
    target_action TEXT NOT NULL,
    result_json TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_analyses_created ON analyses(created_at DESC);

CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER NOT NULL,
    rating TEXT NOT NULL CHECK(rating IN ('up', 'down')),
    comment TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    FOREIGN KEY (analysis_id) REFERENCES analyses(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_feedback_analysis ON feedback(analysis_id);
"""

_REDACT = [
    (re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"), "[email]"),
    (re.compile(r"(?<!\w)\+?\d[\d\s-]{8,}\d(?!\w)"), "[number]"),
    (re.compile(r"\b\d{4,}\b"), "[number]"),
]


def set_db_path(path: Path) -> None:
    """Used by tests to point at a temporary database."""
    global _db_path
    _db_path = Path(path)


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    _db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(_db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with connect() as conn:
        conn.executescript(SCHEMA)


def make_preview(text: str, limit: int = 160) -> str:
    preview = " ".join(text.split())
    for rx, repl in _REDACT:
        preview = rx.sub(repl, preview)
    return preview if len(preview) <= limit else preview[: limit - 1] + "…"


def save_analysis(result: dict) -> tuple[int, str]:
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO analyses (created_at, preview, risk_score, risk_level, techniques, intent, target_action, result_json)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                created_at,
                make_preview(result["text"]),
                result["risk"]["score"],
                result["risk"]["level"],
                json.dumps([t["id"] for t in result["techniques"]]),
                result["intent"]["summary"],
                result["target_action"]["action"],
                json.dumps(result),
            ),
        )
        return int(cur.lastrowid), created_at


def _summary(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "created_at": row["created_at"],
        "preview": row["preview"],
        "risk_score": row["risk_score"],
        "risk_level": row["risk_level"],
        "techniques": json.loads(row["techniques"]),
        "intent": row["intent"],
        "target_action": row["target_action"],
    }


def list_analyses(limit: int = 50, offset: int = 0, search: Optional[str] = None, level: Optional[str] = None) -> tuple[list[dict], int]:
    where, params = [], []
    if search:
        where.append("preview LIKE ?")
        params.append(f"%{search}%")
    if level:
        where.append("risk_level = ?")
        params.append(level.upper())
    clause = (" WHERE " + " AND ".join(where)) if where else ""
    with connect() as conn:
        total = conn.execute(f"SELECT COUNT(*) FROM analyses{clause}", params).fetchone()[0]
        rows = conn.execute(
            f"SELECT id, created_at, preview, risk_score, risk_level, techniques, intent, target_action FROM analyses{clause}"
            " ORDER BY id DESC LIMIT ? OFFSET ?",
            [*params, limit, offset],
        ).fetchall()
    return [_summary(r) for r in rows], int(total)


def get_analysis(analysis_id: int) -> Optional[dict]:
    with connect() as conn:
        row = conn.execute("SELECT id, created_at, result_json FROM analyses WHERE id = ?", (analysis_id,)).fetchone()
    if row is None:
        return None
    result = json.loads(row["result_json"])
    result["id"], result["created_at"] = row["id"], row["created_at"]
    if "recommendations" not in result:
        from app.services.recommendations import build_recommendations
        result["recommendations"] = build_recommendations(
            result.get("risk", {}),
            result.get("techniques", []),
            result.get("emotion", {}),
            result.get("intent", {}),
            result.get("target_action", {}),
        )
    return result


def delete_analysis(analysis_id: int) -> bool:
    with connect() as conn:
        cur = conn.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
        return cur.rowcount > 0


def clear_analyses() -> int:
    with connect() as conn:
        cur = conn.execute("DELETE FROM analyses")
        return cur.rowcount


def save_feedback(analysis_id: int, rating: str, comment: str = "") -> int:
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO feedback (analysis_id, rating, comment, created_at) VALUES (?, ?, ?, ?)",
            (analysis_id, rating, comment, created_at),
        )
        return int(cur.lastrowid)


def get_feedback(analysis_id: int) -> Optional[dict]:
    with connect() as conn:
        row = conn.execute(
            "SELECT rating, comment, created_at FROM feedback WHERE analysis_id = ? ORDER BY id DESC LIMIT 1",
            (analysis_id,),
        ).fetchone()
    if row is None:
        return None
    return {"rating": row["rating"], "comment": row["comment"], "created_at": row["created_at"]}


def feedback_stats() -> dict:
    with connect() as conn:
        rows = conn.execute("SELECT rating, COUNT(*) as cnt FROM feedback GROUP BY rating").fetchall()
    result = {"up": 0, "down": 0, "total": 0}
    for r in rows:
        result[r["rating"]] = r["cnt"]
        result["total"] += r["cnt"]
    return result


def stats() -> dict:
    with connect() as conn:
        rows = conn.execute("SELECT risk_score, risk_level, techniques, target_action, created_at FROM analyses ORDER BY id DESC").fetchall()
    total = len(rows)
    levels = {lvl: 0 for lvl in ("LOW", "MODERATE", "ELEVATED", "HIGH", "CRITICAL")}
    tech_counts: dict[str, int] = {}
    action_counts: dict[str, int] = {}
    for r in rows:
        levels[r["risk_level"]] = levels.get(r["risk_level"], 0) + 1
        for t in json.loads(r["techniques"]):
            tech_counts[t] = tech_counts.get(t, 0) + 1
        action_counts[r["target_action"]] = action_counts.get(r["target_action"], 0) + 1
    return {
        "total": total,
        "average_risk": round(sum(r["risk_score"] for r in rows) / total, 1) if total else 0,
        "high_risk": levels["HIGH"] + levels["CRITICAL"],
        "levels": levels,
        "techniques": dict(sorted(tech_counts.items(), key=lambda kv: -kv[1])),
        "actions": dict(sorted(action_counts.items(), key=lambda kv: -kv[1])),
        "recent_scores": [{"created_at": r["created_at"], "score": r["risk_score"]} for r in rows[:20]][::-1],
    }
