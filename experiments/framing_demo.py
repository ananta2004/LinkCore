import socket

from communication.protocol import send_message, read_message

sender, receiver = socket.socketpair()

with sender, receiver:
    send_message(sender, "Hello")
    send_message(sender, "World")

    with receiver.makefile("rb") as reader:
        print(read_message(reader))
        print(read_message(reader))
