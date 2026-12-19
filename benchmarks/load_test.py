import logging
import random
import socket
import statistics
import sys
import tempfile
import threading
import time
from pathlib import Path

from communication.message import make_message, encode, decode
from communication.protocol import send_message, read_message
from database import inbox
from server import server

logging.getLogger("server").setLevel(logging.ERROR)
MAX_ATTEMPTS = 3
TIMEOUT = 0.3


def attempt(port, message):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=TIMEOUT) as sock:
            with sock.makefile("rb") as reader:
                send_message(sock, encode(message))
                line = read_message(reader)
        return line is not None and decode(line) == {"type": "ack", "id": message["id"]}
    except OSError:
        return False


def run_client(port, count, results, lock):
    mine, failed, retries = [], 0, 0
    for _ in range(count):
        message = make_message("benchmark")
        start = time.perf_counter()
        for n in range(MAX_ATTEMPTS):
            if attempt(port, message):
                mine.append((time.perf_counter() - start) * 1000)
                retries += n
                break
        else:
            failed += 1
            retries += MAX_ATTEMPTS - 1
    with lock:
        results["latencies"].extend(mine)
        results["failed"] += failed
        results["retries"] += retries


def run_benchmark(clients, per_client, drop_rate):
    with tempfile.TemporaryDirectory() as folder:
        inbox.DB_PATH = str(Path(folder) / "bench_inbox.db")
        inbox.create_table()
        server.ack_drop_rate = drop_rate
        listener = server.make_listener(port=0)
        port = listener.getsockname()[1]
        threading.Thread(target=server.serve, args=(listener,), daemon=True).start()

        results = {"latencies": [], "failed": 0, "retries": 0}
        lock = threading.Lock()
        threads = [threading.Thread(target=run_client,
                                    args=(port, per_client, results, lock))
                   for _ in range(clients)]
        start = time.perf_counter()
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        duration = time.perf_counter() - start
        listener.close()
        server.ack_drop_rate = 0.0

    latencies = sorted(results["latencies"])
    total = clients * per_client
    return {
        "clients": clients,
        "total": total,
        "failure_pct": results["failed"] / total * 100,
        "retries": results["retries"],
        "throughput": len(latencies) / duration,
        "avg_ms": statistics.mean(latencies) if latencies else 0,
        "p95_ms": latencies[max(int(len(latencies) * 0.95) - 1, 0)] if latencies else 0,
    }


def main():
    drop_rate = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
    random.seed(1)
    print(f"ACK drop rate: {drop_rate}")
    print(f"{'clients':>7} {'sent':>6} {'fail%':>6} {'retries':>8} "
          f"{'msg/s':>8} {'avg ms':>8} {'p95 ms':>8}")
    for clients in (1, 5, 10, 20):
        r = run_benchmark(clients, 50, drop_rate)
        print(f"{r['clients']:>7} {r['total']:>6} {r['failure_pct']:>6.1f} "
              f"{r['retries']:>8} {r['throughput']:>8.1f} "
              f"{r['avg_ms']:>8.2f} {r['p95_ms']:>8.2f}")


if __name__ == "__main__":
    main()
