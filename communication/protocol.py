def send_message(sock, text):
    if "\n" in text:
        raise ValueError("A message cannot contain a newline")
    sock.sendall((text + "\n").encode())


def read_message(reader):
    line = reader.readline()
    if not line.endswith(b"\n"):
        return None
    return line[:-1].decode()
