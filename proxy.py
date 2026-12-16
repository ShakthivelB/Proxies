import socket
import threading
from urllib.parse import urlsplit

LISTEN_HOST = "127.0.0.1"
LISTEN_PORT = 8080


def relay(src, dst):
    try:
        while True:
            data = src.recv(8192)
            if not data:
                break
            dst.sendall(data)
    except:
        pass


def handle_client(client, addr):
    try:
        request = client.recv(8192)
        if not request:
            client.close()
            return

        first_line = request.split(b"\r\n", 1)[0].decode(errors="ignore")
        parts = first_line.split()

        if len(parts) < 3:
            client.close()
            return

        method, target, version = parts

        print(f"[+] {addr} -> {method} {target}")

        # HTTPS proxying uses CONNECT
        if method.upper() == "CONNECT":
            host, port = target.split(":")
            port = int(port)

            remote = socket.create_connection((host, port))

            client.sendall(
                b"HTTP/1.1 200 Connection Established\r\n\r\n"
            )

            t1 = threading.Thread(target=relay, args=(client, remote))
            t2 = threading.Thread(target=relay, args=(remote, client))

            t1.start()
            t2.start()

            t1.join()
            t2.join()

            remote.close()
            client.close()
            return

        # Normal HTTP request
        parsed = urlsplit(target)

        host = parsed.hostname
        port = parsed.port or 80

        path = parsed.path or "/"
        if parsed.query:
            path += "?" + parsed.query

        remote = socket.create_connection((host, port))

        request_lines = request.split(b"\r\n")

        # Replace absolute proxy URL with normal origin-form path
        request_lines[0] = f"{method} {path} {version}".encode()

        modified_request = b"\r\n".join(request_lines)

        remote.sendall(modified_request)

        while True:
            data = remote.recv(8192)
            if not data:
                break

            client.sendall(data)

        remote.close()
        client.close()

    except Exception as e:
        print(f"[-] Error: {e}")

        try:
            client.close()
        except:
            pass


def start_proxy():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server.bind((LISTEN_HOST, LISTEN_PORT))
    server.listen(50)

    print(f"[+] Proxy listening on {LISTEN_HOST}:{LISTEN_PORT}")

    while True:
        client, addr = server.accept()

        thread = threading.Thread(
            target=handle_client,
            args=(client, addr),
            daemon=True
        )

        thread.start()


if __name__ == "__main__":
    start_proxy()
