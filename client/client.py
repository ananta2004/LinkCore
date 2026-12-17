import socket
import time

from communication.message import make_message, encode, decode
from communication.protocol import send_message, read_message
from database.outbox import create_table, add_message, set_status, get_messages


def deliver(message):
    for attempt in range(1, 4):
        try:
            with socket.create_connection(("127.0.0.1", 5000), timeout=2) as sock:
                with sock.makefile("rb") as reader:
                    send_message(sock, encode(message))
                    line = read_message(reader)
            if line is not None and decode(line) == {"type": "ack", "id": message["id"]}:
                return True
            print(f"Attempt {attempt}: no valid ACK")
        except OSError as error:
            print(f"Attempt {attempt} failed: {error}")
        if attempt < 3:
            time.sleep(1)
    return False


def send_pending():
    for message_id, text in get_messages("pending"):
        message = {"type": "message", "id": message_id, "text": text}
        if not deliver(message):
            print("Server unavailable. Messages remain pending.")
            break
        set_status(message_id, "delivered")
        print(f"Delivered: {text}")


def main():
    create_table()
    send_pending()
    while True:
        text = input("Message (or quit): ")
        if text == "quit":
            break
        message = make_message(text)
        add_message(message["id"], message["text"])
        send_pending()


if __name__ == "__main__":
    main()
