import socket

from communication.message import make_message, encode, decode
from communication.protocol import send_message, read_message


def main():
    with socket.create_connection(("127.0.0.1", 5000)) as client:
        with client.makefile("rb") as reader:
            while True:
                text = input("Message (or quit): ")
                if text == "quit":
                    break
                message = make_message(text)
                send_message(client, encode(message))
                line = read_message(reader)
                if line is None:
                    print("Server disconnected")
                    break
                reply = decode(line)
                if reply["type"] == "ack" and reply["id"] == message["id"]:
                    print(f"Delivered: {message['id']}")
                else:
                    print("Unexpected reply")


if __name__ == "__main__":
    main()
