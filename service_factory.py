import docker
import random
import time
import requests

class ServiceFactory:
    def __init__(self, image_name="honeypot-mock-service"):
        self.client = docker.from_env()
        self.image_name = image_name
        self.active_containers = {}

    def build_image(self):
        print(f"[*] Building Docker image {self.image_name}...")
        try:
            self.client.images.build(path=".", tag=self.image_name, rm=True)
            print("[+] Image built successfully.")
        except docker.errors.BuildError as e:
            print(f"[!] Build failed: {e}")

    def spawn_service(self, service_type, internal_port=9999):
        """
        Spins up a container for a requested service type.
        """
        # In a real dynamic system, we would select different images or env vars 
        # based on service_type. For now, we use the malleable generic image.
        
        # Pick a random high port for the host
        host_port = random.randint(20000, 30000) 
        
        try:
            container = self.client.containers.run(
                self.image_name,
                detach=True,
                ports={f"{internal_port}/tcp": host_port},
                environment={"SERVICE_TYPE": service_type}, # Pass instruction to internal script if sophisticated
                remove=True # Auto-cleanup for now
            )
            
            self.active_containers[host_port] = container.id
            print(f"[+] Spawned {service_type} mock on host port {host_port} (Container ID: {container.id[:12]})")
            return host_port
            
        except docker.errors.DockerException as e:
            print(f"[!] Failed to spawn container: {e}")
            return None

    def kill_service(self, host_port):
        container_id = self.active_containers.get(host_port)
        if container_id:
            try:
                container = self.client.containers.get(container_id)
                container.stop()
                print(f"[-] Stopped container {container_id[:12]}")
                del self.active_containers[host_port]
            except Exception as e:
                print(f"[!] Error stopping container: {e}")

    def list_active_services(self):
        return self.active_containers
