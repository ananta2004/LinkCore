import socket
import threading
import time

from communication.message import make_message, encode, decode
from communication.protocol import send_message, read_message
from database.outbox import create_table, add_message, set_status, get_messages
from monitoring.logger import get_logger

log = get_logger("client")


def send_once(message):
    try:
        with socket.create_connection(("127.0.0.1", 5000), timeout=2) as sock:
            with sock.makefile("rb") as reader:
                send_message(sock, encode(message))
                line = read_message(reader)
        return line is not None and decode(line) == {"type": "ack", "id": message["id"]}
    except (OSError, ValueError):
        return False


def sender():
    server_up = True
    while True:
        for message_id, text in get_messages("pending"):
            message = {"type": "message", "id": message_id, "text": text}
            start = time.perf_counter()
            if not send_once(message):
                if server_up:
                    log.warning("No ACK from server. Will keep retrying.")
                server_up = False
                break
            latency_ms = (time.perf_counter() - start) * 1000
            server_up = True
            set_status(message_id, "delivered", latency_ms)
            log.info(f"Delivered {message_id} in {latency_ms:.2f} ms")
        time.sleep(2)


def main():
    create_table()
    threading.Thread(target=sender, daemon=True).start()
    while True:
        text = input("Message (or quit): ")
        if text == "quit":
            break
        message = make_message(text)
        add_message(message["id"], message["text"])


if __name__ == "__main__":
    main()
