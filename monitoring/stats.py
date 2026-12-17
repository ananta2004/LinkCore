from database.outbox import create_table, run


def message_counts():
    counts = {"pending": 0, "delivered": 0, "failed": 0}
    for status, total in run("SELECT status, COUNT(*) FROM messages GROUP BY status"):
        counts[status] = total
    return counts


if __name__ == "__main__":
    create_table()
    print(message_counts())
