import sqlite3
from contextlib import closing

DB_PATH = "database/outbox.db"


def run(sql, values=()):
    with closing(sqlite3.connect(DB_PATH)) as db:
        with db:
            return db.execute(sql, values).fetchall()


def create_table():
    run("CREATE TABLE IF NOT EXISTS messages "
        "(id TEXT PRIMARY KEY, text TEXT, status TEXT)")
    columns = [row[1] for row in run("PRAGMA table_info(messages)")]
    if "latency_ms" not in columns:
        run("ALTER TABLE messages ADD COLUMN latency_ms REAL")


def add_message(message_id, text):
    run("INSERT INTO messages (id, text, status) VALUES (?, ?, 'pending')",
        (message_id, text))


def set_status(message_id, status, latency_ms=None):
    run("UPDATE messages SET status = ?, latency_ms = ? WHERE id = ?",
        (status, latency_ms, message_id))


def get_messages(status):
    return run("SELECT id, text FROM messages WHERE status = ?", (status,))


def average_latency():
    return run("SELECT AVG(latency_ms) FROM messages")[0][0]



def recent_messages(limit=10):
    rows = run("SELECT id, text, status, latency_ms FROM messages "
               "ORDER BY rowid DESC LIMIT ?", (limit,))
    return [{"id": r[0], "text": r[1], "status": r[2], "latency_ms": r[3]}
            for r in rows]
