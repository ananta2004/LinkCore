import io
import socket

import pytest

from communication.protocol import send_message, read_message


def test_two_messages_stay_separate():
    sender, receiver = socket.socketpair()
    with sender, receiver:
        send_message(sender, "Hello")
        send_message(sender, "World")
        with receiver.makefile("rb") as reader:
            assert read_message(reader) == "Hello"
            assert read_message(reader) == "World"


def test_incomplete_message_returns_none():
    reader = io.BytesIO(b"no newline at the end")
    assert read_message(reader) is None


def test_newline_in_text_is_rejected():
    sender, receiver = socket.socketpair()
    with sender, receiver:
        with pytest.raises(ValueError):
            send_message(sender, "bad\nmessage")

