import socket
import random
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
ack_drop_rate = 0.0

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
                if drop_acks or random.random() < ack_drop_rate:
                    log.warning("Simulating a lost ACK")
                    continue
                send_message(connection, encode(make_ack(message["id"])))
    except ConnectionError:
        log.error(f"Connection lost: {address}")
    finally:
        with clients_lock:
            clients.remove(address)
            log.info(f"Disconnected: {address} (online: {len(clients)})")


def make_listener(host="127.0.0.1", port=5000):
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.bind((host, port))
    listener.listen()
    return listener


def serve(listener):
    while True:
        try:
            connection, address = listener.accept()
        except OSError:
            break
        threading.Thread(
            target=handle_client,
            args=(connection, address),
            daemon=True,
        ).start()


def main():
    create_table()
    listener = make_listener()
    log.info("Server listening (Ctrl+C to stop)")
    try:
        serve(listener)
    except KeyboardInterrupt:
        log.info("Server stopped")
    finally:
        listener.close()


if __name__ == "__main__":
    main()
