import socket
import threading

from communication.protocol import send_message, read_message

clients = set()
clients_lock = threading.Lock()


def handle_client(connection, address):
    with clients_lock:
        clients.add(address)
        print(f"Connected: {address} (online: {len(clients)})")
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
    finally:
        with clients_lock:
            clients.remove(address)
            print(f"Disconnected: {address} (online: {len(clients)})")


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("127.0.0.1", 5000))
        server.listen()
        print("Server listening (Ctrl+C to stop)", flush=True)

        try:
            while True:
                connection, address = server.accept()
                threading.Thread(
                    target=handle_client,
                    args=(connection, address),
                    daemon=True,
                ).start()
        except KeyboardInterrupt:
            print("\nServer stopped")


if __name__ == "__main__":
    main()
