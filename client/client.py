import socket

from communication.protocol import send_message, read_message


def main():
    with socket.create_connection(("127.0.0.1", 5000)) as client:
        with client.makefile("rb") as reader:
            while True:
                text = input("Message (or quit): ")
                if text == "quit":
                    break
                send_message(client, text)
                reply = read_message(reader)
                if reply is None:
                    print("Server disconnected")
                    break
                print(reply)


if __name__ == "__main__":
    main()
