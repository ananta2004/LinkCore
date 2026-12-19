# LinkCore

A Python framework for reliable client-server messaging over TCP, with persistent queuing, acknowledgements, retries, duplicate detection, a monitoring dashboard, tests and benchmarks.

## Architecture

```
 Client process                          Server process
┌──────────────────────┐   TCP :5000   ┌──────────────────────┐
│ input loop           │               │ accept loop          │
│   └─ add_message()   │               │   └─ thread/client   │
│ sender thread        │ ── message ─▶ │ process()            │
│   └─ every 2 s:      │               │   └─ save_if_new()   │
│      send pending    │ ◀──── ACK ─── │ send ACK             │
└─────────┬────────────┘               └──────────┬───────────┘
          │                                       │
   outbox.db (SQLite)                      inbox.db (SQLite)
   pending → delivered                     id PRIMARY KEY
          │
          └──────────── read by ──────────┐
                                          ▼
                              Flask dashboard :8000
                          /api/stats /api/server /api/messages
```

## Features

- Multi-client TCP server (one thread per connection, newline-framed messages)
- Unique message IDs (UUID) and ACKs that quote the message ID
- Client outbox in SQLite: messages survive restarts and are retried automatically
- Server inbox in SQLite: duplicate messages are detected by ID, even after a server restart
- Automatic reconnection: a background thread retries pending messages every 2 seconds
- Logging to files, with per-message delivery latency
- Flask dashboard: server up/down, message counts, average latency, recent messages
- Pytest suite (unit and integration tests) and a load/fault benchmark

## Delivery guarantees

- **Delivery is at-least-once.** If no ACK arrives, the client retries the same message.
- **Processing is effectively-once at the server.** The server stores each message ID once and ACKs repeats without reprocessing them.
- **Not exactly-once.** A message is "failed" from the client's view when no ACK arrives, even though the server may have stored it.
- **Limit:** the client marks messages `delivered` after an ACK, but never `failed`; it retries forever.

## Setup

```bash
git clone git@github.com:ananta2004/LinkCore.git
cd LinkCore
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

Use three terminals, each with the virtual environment active:

```bash
python -m server.server      # message server (port 5000)
python -m client.client      # client: type messages, "quit" to exit
python -m dashboard.app      # dashboard at http://127.0.0.1:8000
```

## Test and benchmark

```bash
python -m pytest -v
python -m benchmarks.load_test 0.0    # normal
python -m benchmarks.load_test 0.2    # 20% of ACKs dropped
```

## Results

Measured on one laptop (WSL2, Ubuntu), with the server and clients in one Python process. Single runs, so treat them as trends.

| Clients | Normal msg/s | Faulty (20% ACK loss) msg/s | Normal avg ms | Faulty avg ms |
|---|---|---|---|---|
| 1 | 602.1 | 13.4 | 1.60 | 74.71 |
| 5 | 776.1 | 52.5 | 5.45 | 71.81 |
| 10 | 772.8 | 94.1 | 11.05 | 65.07 |
| 20 | 695.1 | 137.3 | 25.20 | 75.95 |

- With 20% ACK loss, 0.6 to 1.4% of messages got no ACK after 3 attempts at 5 to 20 clients, though the server had stored them.
- At 10 clients, removing the SQLite write raised throughput from about 800 to about 1170 msg/s.
- Setting WAL mode on every connection lowered throughput by about 20%, so it was not adopted.
- In a manual crash test, 3 messages sent while the server was down were delivered after restart, and the server stored each of the 6 test messages once.

## Project layout

`client/` client and sender thread, `server/` TCP server, `communication/` framing and message format, `database/` outbox and inbox, `monitoring/` logging and statistics, `dashboard/` Flask app, `tests/` Pytest suite, `benchmarks/` load and fault tests, `reports/` saved results.

## Limitations

- The server and client use plain TCP on localhost with no authentication or encryption.
- The client opens a new connection for each message.
- Benchmarks were single runs on one machine.
