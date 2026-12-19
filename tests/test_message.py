from communication.message import make_message, make_ack, encode, decode


def test_messages_get_unique_ids():
    first = make_message("hi")
    second = make_message("hi")
    assert first["id"] != second["id"]


def test_ack_uses_the_same_id_as_the_message():
    message = make_message("hello")
    ack = make_ack(message["id"])
    assert ack["type"] == "ack"
    assert ack["id"] == message["id"]


def test_encode_then_decode_returns_the_same_message():
    message = make_message("hello")
    assert decode(encode(message)) == message
