import sqlite3
from contextlib import closing

DB_PATH = "database/inbox.db"


def create_table():
    with closing(sqlite3.connect(DB_PATH)) as db:
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS received "
                       "(id TEXT PRIMARY KEY, text TEXT)")


def save_if_new(message_id, text):
    with closing(sqlite3.connect(DB_PATH)) as db:
        with db:
            cursor = db.execute(
                "INSERT OR IGNORE INTO received VALUES (?, ?)", (message_id, text))
            return cursor.rowcount == 1
