import socket
import threading

from communication.protocol import send_message, read_message


def handle_client(connection, address):
    print(f"Connected: {address}")
    try:
        with connection, connection.makefile("rb") as reader:
            while True:
                message = read_message(reader)
                if message is None:
                    break
                print(f"Received from {address}: {message}")
                send_message(connection, f"Server got: {message}")
    except ConnectionError:
        print(f"Connection lost: {address}")
    print(f"Disconnected: {address}")


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("127.0.0.1", 5000))
        server.listen()
        print("Server listening (Ctrl+C to stop)", flush=True)

        try:
            while True:
                connection, address = server.accept()
                thread = threading.Thread(
                    target=handle_client,
                    args=(connection, address),
                    daemon=True,
                )
                thread.start()
        except KeyboardInterrupt:
            print("\nServer stopped")


if __name__ == "__main__":
    main()
