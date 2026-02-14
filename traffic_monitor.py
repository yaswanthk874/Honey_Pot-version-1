import socket
import threading
import time
import sys
import select

from ai_engine import AIDecisionEngine
from service_factory import ServiceFactory
from intel_engine import IntelEngine

# Configuration
LISTEN_HOST = "0.0.0.0"
# For demonstration, we listen on a few high-value ports. 
# In a real deployment, we'd use raw sockets or many threads.
INTERESTING_PORTS = [22, 80, 443, 3306, 8080, 21, 23] 

class TrafficMonitor:
    def __init__(self):
        self.intel_engine = IntelEngine()
        self.ai_engine = AIDecisionEngine(self.intel_engine)
        self.service_factory = ServiceFactory()
        self.active_listeners = []
        self.running = True

    def start(self):
        print(f"[*] Starting Traffic Monitor on {LISTEN_HOST}...")
        self.service_factory.build_image()
        
        for port in INTERESTING_PORTS:
            t = threading.Thread(target=self._start_listener, args=(port,))
            t.daemon = True
            t.start()
            self.active_listeners.append(t)
        
        print(f"[*] Monitoring ports: {INTERESTING_PORTS}")
        
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        print("\n[*] Stopping Traffic Monitor...")
        self.running = False
        # Cleanup containers
        active_services = self.service_factory.list_active_services()
        for port, cid in active_services.items():
            self.service_factory.kill_service(port)

    def _start_listener(self, port):
        try:
            server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind((LISTEN_HOST, port))
            server.listen(5)
            
            while self.running:
                client_sock, addr = server.accept()
                threading.Thread(target=self._handle_connection, args=(client_sock, addr, port)).start()
                
        except Exception as e:
            print(f"[!] Error listening on port {port}: {e}")

    def _handle_connection(self, client_sock, addr, dst_port):
        src_ip = addr[0]
        src_port = addr[1]
        
        print(f"[*] Connection from {src_ip}:{src_port} -> Port {dst_port}")
        
        # Peek at initial data if possible, or decide based on connection metadata
        # For protocols like SSH/MySQL, server speaks first usually.
        # But for HTTP, client speaks first.
        # We'll use a short timeout to see if client sends data (scan) or waits (expecting server banner).
        
        client_sock.settimeout(2.0)
        try:
            payload = client_sock.recv(1024)
        except socket.timeout:
            payload = b"" # Client timed out or waiting for us
        except Exception:
            payload = b""
        
        client_sock.settimeout(None) # Reset timeout
        
        # AI Decision
        decision = self.ai_engine.analyze_packet(src_ip, dst_port, payload)
        action = decision.get("action")
        
        print(f"[*] AI Decision for {src_ip}: {action}")

        if action == "tarpit":
            self._tarpit_connection(client_sock)
        elif action == "redirect":
            target_service = decision.get("service_type")
            self._proxy_to_service(client_sock, target_service, dst_port)
        else:
            client_sock.close()

    def _tarpit_connection(self, client_sock):
        """
        The "Slow-Down" Defense.
        Keeps the connection open but sends data extremely slowly or forces waits.
        """
        try:
            # Random banner to entice
            client_sock.send(b"220 Welcome to Secure Server ESMTP Postfix\r\n")
            while True:
                time.sleep(5) # Artificial latency
                # Keep alive trash
                client_sock.send(b"NOOP\r\n")
        except:
            pass
        finally:
            client_sock.close()

    def _proxy_to_service(self, client_sock, service_type, original_port):
        """
        Spins up a container and proxies traffic.
        """
        # 1. Spin up container
        backend_port = self.service_factory.spawn_service(service_type, original_port)
        
        if not backend_port:
            client_sock.close()
            return

        # 2. Connect to backend
        try:
            backend_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            backend_sock.connect(("127.0.0.1", backend_port))
            
            # Forward initial payload if any
            # (Note: if payload was consumed in peek, we might need to send it. 
            # In python socket recv consumes it. So we pass it.)
            
            # 3. Bridge loop
            self._bridge_sockets(client_sock, backend_sock)
            
        except Exception as e:
            print(f"[!] Proxy error: {e}")
        finally:
            client_sock.close()
            # Cleanup backend logic usually handled by factory or periodic cleanup
            self.service_factory.kill_service(backend_port)

    def _bridge_sockets(self, s1, s2):
        sockets = [s1, s2]
        try:
            while True:
                readable, _, _ = select.select(sockets, [], [], 10)
                if not readable:
                    continue
                for s in readable:
                    other = s2 if s is s1 else s1
                    data = s.recv(4096)
                    if not data:
                        return
                    other.sendall(data)
                    
                    # Log data flow here for intelligence
                    # self.intel_engine.log_stream(...)
        except Exception:
            return

if __name__ == "__main__":
    monitor = TrafficMonitor()
    monitor.start()
