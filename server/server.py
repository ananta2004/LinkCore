import socket
import sys
import threading

from communication.message import make_ack, encode, decode
from communication.protocol import send_message, read_message
from database.inbox import create_table, save_if_new
from monitoring.logger import get_logger

log = get_logger("server")
clients = set()
clients_lock = threading.Lock()
drop_acks = "--drop-acks" in sys.argv


def process(message):
    if save_if_new(message["id"], message["text"]):
        log.info(f"Processed {message['id']}: {message['text']}")
    else:
        log.warning(f"Duplicate ignored: {message['id']}")


def handle_client(connection, address):
    with clients_lock:
        clients.add(address)
        log.info(f"Connected: {address} (online: {len(clients)})")
    try:
        with connection, connection.makefile("rb") as reader:
            while True:
                line = read_message(reader)
                if line is None:
                    break
                message = decode(line)
                process(message)
                if drop_acks:
                    log.warning("Simulating a lost ACK")
                    continue
                send_message(connection, encode(make_ack(message["id"])))
    except ConnectionError:
        log.error(f"Connection lost: {address}")
    finally:
        with clients_lock:
            clients.remove(address)
            log.info(f"Disconnected: {address} (online: {len(clients)})")


def main():
    create_table()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("127.0.0.1", 5000))
        server.listen()
        log.info("Server listening (Ctrl+C to stop)")

        try:
            while True:
                connection, address = server.accept()
                threading.Thread(
                    target=handle_client,
                    args=(connection, address),
                    daemon=True,
                ).start()
        except KeyboardInterrupt:
            log.info("Server stopped")


if __name__ == "__main__":
    main()
