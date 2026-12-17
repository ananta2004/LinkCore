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


def add_message(message_id, text):
    run("INSERT INTO messages VALUES (?, ?, 'pending')", (message_id, text))


def set_status(message_id, status):
    run("UPDATE messages SET status = ? WHERE id = ?", (status, message_id))


def get_messages(status):
    return run("SELECT id, text FROM messages WHERE status = ?", (status,))
