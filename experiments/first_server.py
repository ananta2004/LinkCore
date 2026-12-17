import socket

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", 5000))
    server.listen()
    print("Server listening", flush=True)

    connection, address = server.accept()
    with connection:
        data = connection.recv(1024)
        print(f"Received: {data.decode()}")
        connection.sendall("Message received".encode())
