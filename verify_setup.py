import sys
import os

print("[*] Verifying Python Environment...")

try:
    import docker
    print("[+] Docker SDK imported.")
except ImportError:
    print("[-] Docker SDK NOT found.")
    sys.exit(1)

try:
    import scapy.all
    print("[+] Scapy imported.")
except ImportError:
    print("[-] Scapy NOT found (might be expected if using socket fallback).")

try:
    client = docker.from_env()
    client.ping()
    print("[+] Docker Daemon is accessible.")
except Exception as e:
    print(f"[-] Docker Daemon NOT accessible: {e}")
    # Don't exit, maybe user just needs to start Docker Desktop
    
print("[*] Checking Project Modules...")
try:
    from ai_engine import AIDecisionEngine
    from service_factory import ServiceFactory
    from intel_engine import IntelEngine
    # from traffic_monitor import TrafficMonitor # Avoid importing main as it might run if not careful, though it has if __name__ main
    print("[+] Project modules imported successfully.")
except ImportError as e:
    print(f"[-] Project module import failed: {e}")
    sys.exit(1)

print("[+] Verification Check Passed!")
