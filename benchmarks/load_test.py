import logging
import statistics
import socket
import tempfile
import threading
import time
from pathlib import Path

from communication.message import make_message, encode, decode
from communication.protocol import send_message, read_message
from database import inbox
from server import server

logging.getLogger("server").setLevel(logging.WARNING)


def run_client(port, count, latencies, lock):
    mine = []
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=5) as sock:
            with sock.makefile("rb") as reader:
                for _ in range(count):
                    message = make_message("benchmark")
                    start = time.perf_counter()
                    send_message(sock, encode(message))
                    line = read_message(reader)
                    ack = {"type": "ack", "id": message["id"]}
                    if line is None or decode(line) != ack:
                        break
                    mine.append((time.perf_counter() - start) * 1000)
    except OSError:
        pass
    with lock:
        latencies.extend(mine)


def run_benchmark(clients, per_client):
    with tempfile.TemporaryDirectory() as folder:
        inbox.DB_PATH = str(Path(folder) / "bench_inbox.db")
        inbox.create_table()
        listener = server.make_listener(port=0)
        port = listener.getsockname()[1]
        threading.Thread(target=server.serve, args=(listener,), daemon=True).start()

        latencies, lock = [], threading.Lock()
        threads = [
            threading.Thread(target=run_client, args=(port, per_client, latencies, lock))
            for _ in range(clients)
        ]
        start = time.perf_counter()
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        duration = time.perf_counter() - start
        listener.close()

    total = clients * per_client
    delivered = len(latencies)
    latencies.sort()
    return {
        "clients": clients,
        "total": total,
        "delivered": delivered,
        "failure_pct": (total - delivered) / total * 100,
        "throughput": delivered / duration,
        "avg_ms": statistics.mean(latencies) if latencies else 0,
        "p95_ms": latencies[int(len(latencies) * 0.95) - 1] if latencies else 0,
    }


def main():
    print(f"{'clients':>7} {'sent':>6} {'ok':>6} {'fail%':>6} "
          f"{'msg/s':>8} {'avg ms':>8} {'p95 ms':>8}")
    for clients in (1, 5, 10, 20):
        r = run_benchmark(clients, 50)
        print(f"{r['clients']:>7} {r['total']:>6} {r['delivered']:>6} "
              f"{r['failure_pct']:>6.1f} {r['throughput']:>8.1f} "
              f"{r['avg_ms']:>8.2f} {r['p95_ms']:>8.2f}")


if __name__ == "__main__":
    main()

