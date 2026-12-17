import socket
import sys
import threading

from communication.message import make_ack, encode, decode
from communication.protocol import send_message, read_message

clients = set()
clients_lock = threading.Lock()
processed_ids = set()
processed_lock = threading.Lock()
drop_next_ack = "--drop-first-ack" in sys.argv


def process(message):
    with processed_lock:
        if message["id"] in processed_ids:
            print(f"Duplicate ignored: {message['id']}")
            return
        print(f"Processed {message['id']}: {message['text']}")
        processed_ids.add(message["id"])


def handle_client(connection, address):
    global drop_next_ack
    with clients_lock:
        clients.add(address)
        print(f"Connected: {address} (online: {len(clients)})")
    try:
        with connection, connection.makefile("rb") as reader:
            while True:
                line = read_message(reader)
                if line is None:
                    break
                message = decode(line)
                process(message)
                if drop_next_ack:
                    drop_next_ack = False
                    print("Simulating a lost ACK")
                    continue
                send_message(connection, encode(make_ack(message["id"])))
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
