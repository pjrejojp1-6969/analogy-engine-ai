"""
SQLite database layer for AnalogyEngine AI.
Manages relational storage for generated analogies and their concept-to-hobby mappings.
"""

import json
import os
import sqlite3
from contextlib import contextmanager
from typing import Any, Dict, List, Optional

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
DB_PATH = os.path.join(INSTANCE_DIR, "analogy_engine.db")


@contextmanager
def get_connection(db_path: str = DB_PATH):
    """Yield a SQLite connection with Row access and foreign keys enabled."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: str = DB_PATH, seed_sample: bool = True) -> None:
    """Create database tables if they do not exist and optionally seed one sample entry."""
    with get_connection(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS analogies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                concept TEXT NOT NULL,
                hobby TEXT NOT NULL DEFAULT 'Cricket',
                depth TEXT NOT NULL DEFAULT 'balanced',
                headline TEXT NOT NULL,
                analogy_story TEXT NOT NULL,
                key_takeaways TEXT NOT NULL DEFAULT '[]',
                limits_of_analogy TEXT NOT NULL DEFAULT '[]',
                quiz_question TEXT NOT NULL DEFAULT '',
                clarity_score INTEGER NOT NULL DEFAULT 80,
                grade_level REAL NOT NULL DEFAULT 8.0,
                is_starred INTEGER NOT NULL DEFAULT 0,
                engine TEXT NOT NULL DEFAULT 'gemini',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS concept_mappings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analogy_id INTEGER NOT NULL,
                technical_term TEXT NOT NULL,
                hobby_equivalent TEXT NOT NULL,
                explanation TEXT NOT NULL,
                hobby TEXT NOT NULL DEFAULT 'Cricket',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (analogy_id) REFERENCES analogies(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_analogies_created ON analogies(created_at DESC);
            CREATE INDEX IF NOT EXISTS idx_analogies_hobby ON analogies(hobby);
            CREATE INDEX IF NOT EXISTS idx_mappings_term ON concept_mappings(technical_term);
            """
        )

        if seed_sample:
            existing = conn.execute("SELECT COUNT(*) AS cnt FROM analogies").fetchone()["cnt"]
            if existing == 0:
                _seed_initial_record(conn)


def _seed_initial_record(conn: sqlite3.Connection) -> None:
    """Seed one realistic sample so the dashboard and mapping bank look populated on first launch."""
    story = (
        "Imagine a mystery spinner bowling a delivery in a night match, and the stadium floodlights "
        "flicker off the instant the ball leaves his hand. While the ball is in mid-air, the batter "
        "cannot see whether it is a leg-break spinning away or a googly turning back in—in fact, "
        "until the ball pitches and the lights come back on, it behaves as a blend of both possibilities "
        "at once. That mid-air blend is Quantum Superposition. The moment the ball hits the pitch and "
        "the batter or umpire observes it, the mystery collapses into one definite delivery: either a "
        "leg-break or a googly, never both."
    )
    takeaways = [
        "Superposition means a quantum particle exists in a combination of possible states until measured.",
        "Observation (measurement) forces the particle to settle into a single definite outcome.",
        "Just like a bowler's seam position sets the odds of a googly vs. leg-break, quantum probabilities decide how likely each outcome is.",
    ]
    limits = [
        "In cricket, the ball secretly already has a spin direction in mid-air; in true quantum physics, the particle genuinely has no fixed state before measurement.",
        "Quantum states can interfere with each other like waves, which a physical cricket ball cannot do.",
    ]
    mappings = [
        ("Quantum Superposition", "Unseen Mystery Delivery in Mid-Air", "Exists as a blend of possible outcomes before being observed."),
        ("Wave Function Collapse", "Ball Pitching Under Floodlights", "The exact moment observation locks the system into one real result."),
        ("Probability Amplitude", "Bowler's Wrist & Seam Odds", "Determines how likely each final state is when measured."),
        ("Observer / Measurement", "Batter & Hawk-Eye Camera", "Any interaction that forces the quantum state to reveal itself."),
    ]

    cur = conn.execute(
        """
        INSERT INTO analogies (
            concept, hobby, depth, headline, analogy_story,
            key_takeaways, limits_of_analogy, quiz_question,
            clarity_score, grade_level, is_starred, engine
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "Quantum Superposition",
            "Cricket",
            "balanced",
            "Quantum Superposition is a Mystery Spin Delivery Before It Pitches",
            story,
            json.dumps(takeaways),
            json.dumps(limits),
            "If the batter never looks at the ball until it hits the stumps, what represents the 'measurement' in this cricket analogy?",
            74,
            8.4,
            1,
            "sample",
        ),
    )
    analogy_id = cur.lastrowid

    conn.executemany(
        """
        INSERT INTO concept_mappings (analogy_id, technical_term, hobby_equivalent, explanation, hobby)
        VALUES (?, ?, ?, ?, ?)
        """,
        [(analogy_id, t, h, e, "Cricket") for t, h, e in mappings],
    )


def _row_to_analogy(row: sqlite3.Row, mappings: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """Convert a SQLite row into an API-ready dictionary."""
    item = {
        "id": row["id"],
        "concept": row["concept"],
        "hobby": row["hobby"],
        "depth": row["depth"],
        "headline": row["headline"],
        "analogy_story": row["analogy_story"],
        "key_takeaways": json.loads(row["key_takeaways"] or "[]"),
        "limits_of_analogy": json.loads(row["limits_of_analogy"] or "[]"),
        "quiz_question": row["quiz_question"],
        "clarity_score": row["clarity_score"],
        "grade_level": row["grade_level"],
        "is_starred": bool(row["is_starred"]),
        "engine": row["engine"],
        "created_at": row["created_at"],
    }
    if mappings is not None:
        item["mappings"] = mappings
    return item


def save_analogy(payload: Dict[str, Any], db_path: str = DB_PATH) -> Dict[str, Any]:
    """Persist a generated analogy and its concept-to-hobby mappings."""
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO analogies (
                concept, hobby, depth, headline, analogy_story,
                key_takeaways, limits_of_analogy, quiz_question,
                clarity_score, grade_level, is_starred, engine
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["concept"],
                payload["hobby"],
                payload["depth"],
                payload["headline"],
                payload["analogy_story"],
                json.dumps(payload.get("key_takeaways", [])),
                json.dumps(payload.get("limits_of_analogy", [])),
                payload.get("quiz_question", ""),
                int(payload.get("clarity_score", 75)),
                float(payload.get("grade_level", 8.0)),
                0,
                payload.get("engine", "gemini"),
            ),
        )
        analogy_id = cur.lastrowid

        mappings = payload.get("mappings", [])
        if mappings:
            conn.executemany(
                """
                INSERT INTO concept_mappings (analogy_id, technical_term, hobby_equivalent, explanation, hobby)
                VALUES (?, ?, ?, ?, ?)
                """,
                [
                    (
                        analogy_id,
                        m["technical_term"].strip(),
                        m["hobby_equivalent"].strip(),
                        m["explanation"].strip(),
                        payload["hobby"],
                    )
                    for m in mappings
                    if m.get("technical_term") and m.get("hobby_equivalent")
                ],
            )

        row = conn.execute("SELECT * FROM analogies WHERE id = ?", (analogy_id,)).fetchone()
        m_rows = conn.execute(
            "SELECT id, analogy_id, technical_term, hobby_equivalent, explanation, hobby, created_at FROM concept_mappings WHERE analogy_id = ? ORDER BY id ASC",
            (analogy_id,),
        ).fetchall()
        return _row_to_analogy(row, [dict(m) for m in m_rows])


def list_analogies(
    search: str = "",
    hobby: str = "",
    starred_only: bool = False,
    db_path: str = DB_PATH,
) -> List[Dict[str, Any]]:
    """List saved analogies ordered newest first with optional filters."""
    clauses = []
    params: List[Any] = []

    if search.strip():
        pattern = f"%{search.strip()}%"
        clauses.append("(concept LIKE ? OR hobby LIKE ? OR headline LIKE ? OR analogy_story LIKE ?)")
        params.extend([pattern, pattern, pattern, pattern])

    if hobby and hobby != "All":
        clauses.append("LOWER(hobby) = LOWER(?)")
        params.append(hobby)

    if starred_only:
        clauses.append("is_starred = 1")

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    query = f"""
        SELECT a.*,
               (SELECT COUNT(*) FROM concept_mappings m WHERE m.analogy_id = a.id) AS mapping_count
        FROM analogies a
        {where_sql}
        ORDER BY a.created_at DESC, a.id DESC
    """

    with get_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
        results = []
        for row in rows:
            item = _row_to_analogy(row)
            item["mapping_count"] = row["mapping_count"]
            results.append(item)
        return results


def get_analogy(analogy_id: int, db_path: str = DB_PATH) -> Optional[Dict[str, Any]]:
    """Fetch a single analogy with its concept-to-hobby mappings."""
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM analogies WHERE id = ?", (analogy_id,)).fetchone()
        if not row:
            return None
        m_rows = conn.execute(
            """
            SELECT id, analogy_id, technical_term, hobby_equivalent, explanation, hobby, created_at
            FROM concept_mappings
            WHERE analogy_id = ?
            ORDER BY id ASC
            """,
            (analogy_id,),
        ).fetchall()
        return _row_to_analogy(row, [dict(m) for m in m_rows])


def toggle_star(analogy_id: int, db_path: str = DB_PATH) -> Optional[bool]:
    """Toggle starred status for an analogy."""
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT is_starred FROM analogies WHERE id = ?", (analogy_id,)).fetchone()
        if not row:
            return None
        new_val = 0 if row["is_starred"] else 1
        conn.execute("UPDATE analogies SET is_starred = ? WHERE id = ?", (new_val, analogy_id))
        return bool(new_val)


def delete_analogy(analogy_id: int, db_path: str = DB_PATH) -> bool:
    """Delete an analogy and its cascaded mappings."""
    with get_connection(db_path) as conn:
        cur = conn.execute("DELETE FROM analogies WHERE id = ?", (analogy_id,))
        return cur.rowcount > 0


def list_mappings(
    search: str = "",
    hobby: str = "",
    db_path: str = DB_PATH,
) -> List[Dict[str, Any]]:
    """List all concept-to-hobby mappings joined with their parent analogy concept."""
    clauses = []
    params: List[Any] = []

    if search.strip():
        pattern = f"%{search.strip()}%"
        clauses.append("(m.technical_term LIKE ? OR m.hobby_equivalent LIKE ? OR m.explanation LIKE ? OR a.concept LIKE ?)")
        params.extend([pattern, pattern, pattern, pattern])

    if hobby and hobby != "All":
        clauses.append("LOWER(m.hobby) = LOWER(?)")
        params.append(hobby)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    query = f"""
        SELECT m.id, m.analogy_id, m.technical_term, m.hobby_equivalent, m.explanation, m.hobby, m.created_at,
               a.concept AS parent_concept
        FROM concept_mappings m
        JOIN analogies a ON a.id = m.analogy_id
        {where_sql}
        ORDER BY m.id DESC
    """

    with get_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def delete_mapping(mapping_id: int, db_path: str = DB_PATH) -> bool:
    """Delete a single concept mapping."""
    with get_connection(db_path) as conn:
        cur = conn.execute("DELETE FROM concept_mappings WHERE id = ?", (mapping_id,))
        return cur.rowcount > 0


def get_stats(db_path: str = DB_PATH) -> Dict[str, Any]:
    """Compute dashboard KPI statistics."""
    with get_connection(db_path) as conn:
        a_stats = conn.execute(
            """
            SELECT
                COUNT(*) AS total_analogies,
                SUM(CASE WHEN is_starred = 1 THEN 1 ELSE 0 END) AS starred_analogies,
                AVG(clarity_score) AS avg_clarity
            FROM analogies
            """
        ).fetchone()
        m_count = conn.execute("SELECT COUNT(*) AS total_mappings FROM concept_mappings").fetchone()["total_mappings"]

        avg_clarity = a_stats["avg_clarity"]
        return {
            "total_analogies": a_stats["total_analogies"] or 0,
            "starred_analogies": a_stats["starred_analogies"] or 0,
            "total_mappings": m_count or 0,
            "avg_clarity": int(round(avg_clarity)) if avg_clarity is not None else 0,
        }
