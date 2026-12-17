import socket
import time

from communication.message import make_message, encode, decode
from communication.protocol import send_message, read_message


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


def main():
    while True:
        text = input("Message (or quit): ")
        if text == "quit":
            break
        message = make_message(text)
        if deliver(message):
            print(f"Delivered: {message['id']}")
        else:
            print(f"Failed: {message['id']}")


if __name__ == "__main__":
    main()

