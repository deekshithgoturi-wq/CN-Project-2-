import socket
import threading

HOST = "0.0.0.0"          # listen on all interfaces
PORT = 5300               # port used by our DNS service
BUFFER_SIZE = 1024

# Optional local records (checked first, like a hosts file)
LOCAL_RECORDS = {
    "myserver.local": ["192.168.1.10"],
    "printer.local": ["192.168.1.20"],
}

cache = {}                # domain -> list of IPs
cache_lock = threading.Lock()


def resolve(domain):
    """Return (list_of_ips, source) or raise socket.gaierror."""
    domain = domain.lower().strip()

    if domain in LOCAL_RECORDS:
        return LOCAL_RECORDS[domain], "LOCAL"

    with cache_lock:
        if domain in cache:
            return cache[domain], "CACHE"

    # Ask the operating system's resolver (which queries real DNS servers)
    _, _, ips = socket.gethostbyname_ex(domain)
    with cache_lock:
        cache[domain] = ips
    return ips, "DNS"


def handle_client(conn, addr):
    print(f"[+] Connected: {addr}")
    try:
        while True:
            data = conn.recv(BUFFER_SIZE)
            if not data:
                break
            domain = data.decode().strip()
            if domain.lower() == "exit":
                break
            print(f"[?] Query from {addr}: {domain}")
            try:
                ips, source = resolve(domain)
                reply = f"OK {','.join(ips)} {source}"
            except socket.gaierror:
                reply = "ERROR Domain not found"
            except UnicodeError:
                reply = "ERROR Invalid domain name"
            conn.sendall(reply.encode())
            print(f"[!] Reply  to {addr}: {reply}")
    finally:
        conn.close()
        print(f"[-] Disconnected: {addr}")


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(5)
    print(f"DNS server listening on port {PORT} ...")
    try:
        while True:
            conn, addr = server.accept()
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.close()


if __name__ == "__main__":
    main()
