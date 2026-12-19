from database import inbox


def test_new_message_is_saved(tmp_path, monkeypatch):
    monkeypatch.setattr(inbox, "DB_PATH", str(tmp_path / "test_inbox.db"))
    inbox.create_table()
    assert inbox.save_if_new("id-1", "hello") is True


def test_repeated_id_is_detected_as_duplicate(tmp_path, monkeypatch):
    monkeypatch.setattr(inbox, "DB_PATH", str(tmp_path / "test_inbox.db"))
    inbox.create_table()
    assert inbox.save_if_new("id-1", "hello") is True
    assert inbox.save_if_new("id-1", "hello") is False


def test_different_ids_are_both_saved(tmp_path, monkeypatch):
    monkeypatch.setattr(inbox, "DB_PATH", str(tmp_path / "test_inbox.db"))
    inbox.create_table()
    assert inbox.save_if_new("id-1", "a") is True
    assert inbox.save_if_new("id-2", "b") is True
