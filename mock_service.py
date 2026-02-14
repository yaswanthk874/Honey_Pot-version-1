# mock_service.py
import sys
import socket
import threading
import time

def handle_client(client_socket):
    try:
        request = client_socket.recv(1024)
        print(f"[*] Received: {request}")
        # Simple echo for now, or specific protocol emulation
        client_socket.send(b"Access Denied\n")
    except Exception as e:
        print(f"[!] Error: {e}")
    finally:
        client_socket.close()

def start_server(port):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("0.0.0.0", port))
    server.listen(5)
    print(f"[*] Listening on {port}")

    while True:
        client, addr = server.accept()
        print(f"[*] Accepted connection from {addr[0]}:{addr[1]}")
        client_handler = threading.Thread(target=handle_client, args=(client,))
        client_handler.start()

if __name__ == "__main__":
    # In a real scenario, arguments would determine which service to emulate
    # For now, just listen on a default port or 9999
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 9999
    start_server(port)
