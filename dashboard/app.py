import socket

from flask import Flask, jsonify, render_template

from database.outbox import create_table, average_latency,recent_messages
from monitoring.stats import message_counts

app = Flask(__name__)


def server_is_up():
    try:
        with socket.create_connection(("127.0.0.1", 5000), timeout=1):
            return True
    except OSError:
        return False


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/stats")
def stats():
    latency = average_latency()
    return jsonify({
        "counts": message_counts(),
        "average_latency_ms": round(latency, 2) if latency is not None else None,
    })


@app.route("/api/server")
def server_status():
    return jsonify({"up": server_is_up()})

@app.route("/api/messages")
def messages():
    return jsonify(recent_messages())

if __name__ == "__main__":
    create_table()
    app.run(host="127.0.0.1", port=8000)
