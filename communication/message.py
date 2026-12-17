import json
import uuid


def make_message(text):
    return {"type": "message", "id": str(uuid.uuid4()), "text": text}


def make_ack(message_id):
    return {"type": "ack", "id": message_id}


def encode(data):
    return json.dumps(data)


def decode(line):
    return json.loads(line)

