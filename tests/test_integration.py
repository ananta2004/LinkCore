import socket
import sqlite3
import threading
from contextlib import closing

import pytest

from communication.message import make_message, encode, decode
from communication.protocol import send_message, read_message
from database import inbox
from server import server


@pytest.fixture
def port(tmp_path, monkeypatch):
    monkeypatch.setattr(inbox, "DB_PATH", str(tmp_path / "test_inbox.db"))
    inbox.create_table()
    listener = server.make_listener(port=0)
    threading.Thread(target=server.serve, args=(listener,), daemon=True).start()
    yield listener.getsockname()[1]
    listener.close()


def send_and_wait(port, message):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5) as sock:
            with sock.makefile("rb") as reader:
                send_message(sock, encode(message))
                line = read_message(reader)
        return decode(line) if line is not None else None
    except OSError:
        return None


def stored_count():
    with closing(sqlite3.connect(inbox.DB_PATH)) as db:
        return db.execute("SELECT COUNT(*) FROM received").fetchone()[0]


def test_server_acknowledges_a_message(port):
    message = make_message("hello")
    assert send_and_wait(port, message) == {"type": "ack", "id": message["id"]}
    assert stored_count() == 1


def test_duplicate_is_acknowledged_but_stored_once(port):
    message = make_message("hello")
    assert send_and_wait(port, message) is not None
    assert send_and_wait(port, message) is not None
    assert stored_count() == 1


def test_lost_ack_then_retry_does_not_duplicate(port, monkeypatch):
    message = make_message("hello")

    monkeypatch.setattr(server, "drop_acks", True)
    assert send_and_wait(port, message) is None
    assert stored_count() == 1

    monkeypatch.setattr(server, "drop_acks", False)
    assert send_and_wait(port, message) == {"type": "ack", "id": message["id"]}
    assert stored_count() == 1
