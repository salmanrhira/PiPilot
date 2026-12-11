
import sqlite3
import json
from datetime import datetime

DB_NAME = "pipilot.db"


def connect():
    return sqlite3.connect(DB_NAME)


def init_database():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                sensor TEXT NOT NULL,
                operator TEXT NOT NULL,
                threshold REAL NOT NULL,
                then_actions TEXT NOT NULL,
                else_actions TEXT,
                enabled INTEGER DEFAULT 1,
                created_at TEXT
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)

        db.execute("""
            INSERT OR IGNORE INTO settings (key, value)
            VALUES ('monitoring_enabled', '1')
        """)


def create_rule(name, sensor, operator, threshold,
                then_actions, else_actions=None):

    if sensor not in {"temperature", "humidity", "distance", "gas"}:
        raise ValueError("Invalid sensor")

    if operator not in {"greater_than", "less_than", "equal"}:
        raise ValueError("Invalid operator")

    if not isinstance(threshold, (int, float)):
        raise ValueError("Invalid threshold")

    if not isinstance(then_actions, list) or not then_actions:
        raise ValueError("Invalid actions")

    if else_actions is not None and not isinstance(else_actions, list):
        raise ValueError("Invalid else actions")

    with connect() as db:
        cursor = db.execute("""
            INSERT INTO rules
            (name, sensor, operator, threshold,
             then_actions, else_actions, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            name,
            sensor,
            operator,
            float(threshold),
            json.dumps(then_actions),
            json.dumps(else_actions) if else_actions else None,
            datetime.now().isoformat()
        ))

        return cursor.lastrowid


def get_rules(enabled_only=False):
    with connect() as db:
        query = "SELECT * FROM rules"

        if enabled_only:
            query += " WHERE enabled = 1"

        rows = db.execute(query).fetchall()

    rules = []

    for row in rows:
        rules.append({
            "id": row[0],
            "name": row[1],
            "sensor": row[2],
            "operator": row[3],
            "threshold": row[4],
            "then_actions": json.loads(row[5]),
            "else_actions": json.loads(row[6]) if row[6] else [],
            "enabled": bool(row[7])
        })

    return rules


def set_rule_enabled(rule_id, enabled):
    with connect() as db:
        db.execute(
            "UPDATE rules SET enabled = ? WHERE id = ?",
            (int(enabled), rule_id)
        )


def delete_rule(rule_id):
    with connect() as db:
        db.execute("DELETE FROM rules WHERE id = ?", (rule_id,))


def set_monitoring(enabled):
    with connect() as db:
        db.execute("""
            INSERT OR REPLACE INTO settings (key, value)
            VALUES ('monitoring_enabled', ?)
        """, ("1" if enabled else "0",))


def is_monitoring_enabled():
    with connect() as db:
        row = db.execute("""
            SELECT value FROM settings
            WHERE key = 'monitoring_enabled'
        """).fetchone()

    return row is not None and row[0] == "1"
