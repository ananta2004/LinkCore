import pytest

from database import outbox


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(outbox, "DB_PATH", str(tmp_path / "test_outbox.db"))
    outbox.create_table()


def test_new_message_starts_as_pending(db):
    outbox.add_message("id-1", "hello")
    assert outbox.get_messages("pending") == [("id-1", "hello")]


def test_delivered_message_leaves_pending(db):
    outbox.add_message("id-1", "hello")
    outbox.set_status("id-1", "delivered", 12.5)
    assert outbox.get_messages("pending") == []
    assert outbox.get_messages("delivered") == [("id-1", "hello")]


def test_average_latency_uses_saved_times(db):
    outbox.add_message("id-1", "a")
    outbox.add_message("id-2", "b")
    outbox.set_status("id-1", "delivered", 10.0)
    outbox.set_status("id-2", "delivered", 20.0)
    assert outbox.average_latency() == 15.0


def test_recent_messages_lists_newest_first(db):
    outbox.add_message("id-1", "first")
    outbox.add_message("id-2", "second")
    assert [m["text"] for m in outbox.recent_messages()] == ["second", "first"]
