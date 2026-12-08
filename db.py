"""Accès à la base SQLite de Masrouf."""
import sqlite3
from datetime import date, datetime

DB_PATH = "masrouf.db"


def get_conn(path=None):
    conn = sqlite3.connect(path or DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(path=None):
    with get_conn(path) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day TEXT NOT NULL,
            label TEXT NOT NULL,
            amount REAL NOT NULL CHECK (amount > 0),
            category TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS corrections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            label TEXT NOT NULL,
            category TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        """)


def add_expense(label, amount, category, day=None, path=None):
    day = day or date.today().isoformat()
    with get_conn(path) as conn:
        cur = conn.execute(
            "INSERT INTO expenses (day, label, amount, category, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (day, label, amount, category, datetime.now().isoformat()),
        )
        return cur.lastrowid


def list_expenses(month=None, path=None):
    """month au format 'YYYY-MM' (par défaut : mois courant)."""
    month = month or date.today().strftime("%Y-%m")
    with get_conn(path) as conn:
        rows = conn.execute(
            "SELECT * FROM expenses WHERE day LIKE ? ORDER BY day DESC, id DESC",
            (month + "%",),
        ).fetchall()
    return [dict(r) for r in rows]


def update_category(expense_id, category, path=None):
    with get_conn(path) as conn:
        conn.execute(
            "UPDATE expenses SET category = ? WHERE id = ?", (category, expense_id)
        )


def delete_expense(expense_id, path=None):
    with get_conn(path) as conn:
        conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))


def add_correction(label, category, path=None):
    with get_conn(path) as conn:
        conn.execute(
            "INSERT INTO corrections (label, category) VALUES (?, ?)",
            (label, category),
        )


def get_corrections(path=None):
    with get_conn(path) as conn:
        rows = conn.execute("SELECT label, category FROM corrections").fetchall()
    return [(r["label"], r["category"]) for r in rows]


def set_budget(amount, path=None):
    with get_conn(path) as conn:
        conn.execute(
            "INSERT INTO settings (key, value) VALUES ('budget', ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (str(amount),),
        )


def get_budget(default=300.0, path=None):
    with get_conn(path) as conn:
        row = conn.execute(
            "SELECT value FROM settings WHERE key = 'budget'"
        ).fetchone()
    return float(row["value"]) if row else default