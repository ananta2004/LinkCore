import socket

from communication.protocol import send_message, read_message


def handle_client(connection):
    with connection, connection.makefile("rb") as reader:
        while True:
            message = read_message(reader)
            if message is None:
                break
            print(f"Received: {message}")
            send_message(connection, f"Server got: {message}")


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("127.0.0.1", 5000))
        server.listen()
        print("Server listening", flush=True)

        connection, address = server.accept()
        print("Client connected")
        handle_client(connection)
        print("Client disconnected")


if __name__ == "__main__":
    main()
