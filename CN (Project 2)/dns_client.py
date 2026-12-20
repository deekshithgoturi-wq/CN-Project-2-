import socket

SERVER_IP = "127.0.0.1"   # change to the server PC's IP on a real network
PORT = 5300


def main():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client.connect((SERVER_IP, PORT))
    except ConnectionRefusedError:
        print("Cannot connect. Is the server running?")
        return

    print("DNS Client. Type a domain name (or 'exit' to quit).")
    while True:
        domain = input("Domain> ").strip()
        if not domain:
            continue
        if domain.lower() == "exit":
            client.sendall(b"exit")
            break
        client.sendall(domain.encode())
        reply = client.recv(1024).decode()

        if reply.startswith("OK"):
            _, ips, source = reply.split()
            print(f"  {domain} -> {ips}   (source: {source})")
        else:
            print(f"  {reply}")
    client.close()


if __name__ == "__main__":
    main()
