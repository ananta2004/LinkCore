import tempfile
from pathlib import Path

from benchmarks import load_test
from database import inbox
from server import server


def main():
    original = inbox.save_if_new
    for label, patched in (("with SQLite write", None),
                           ("without SQLite write", lambda i, t: True)):
        server.save_if_new = patched or original
        print(f"\n--- {label} ---")
        for _ in range(3):
            r = load_test.run_benchmark(10, 50, 0.0)
            print(f"{r['throughput']:8.1f} msg/s  avg {r['avg_ms']:.2f} ms  "
                  f"p95 {r['p95_ms']:.2f} ms  retries {r['retries']}")


if __name__ == "__main__":
    main()
