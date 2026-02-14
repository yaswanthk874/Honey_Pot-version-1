import random

class AIDecisionEngine:
    def __init__(self, intel_engine):
        self.intel_engine = intel_engine

    def analyze_packet(self, src_ip, dst_port, payload=""):
        """
        Analyzes the incoming packet and decides on an action.
        Returns a dictionary with the decision.
        """
        decision = {
            "action": "pass", # pass, block, tarpit, redirect
            "service_type": None,
            "confidence": 0.0
        }

        # Basic Heuristics
        if self._is_scan(payload, dst_port):
            decision["action"] = "tarpit"
            decision["confidence"] = 0.9
            self.intel_engine.log_event("scan", src_ip, 0, dst_port, payload, "tarpit")
            return decision

        # In a real system, we would ask an LLM here for complex payloads.
        # For now, we simulate "service probing" detection.
        service_map = {
            22: "ssh",
            80: "http",
            443: "https",
            3306: "mysql"
        }
        
        if dst_port in service_map:
            decision["action"] = "redirect"
            decision["service_type"] = service_map[dst_port]
            decision["confidence"] = 0.8
            self.intel_engine.log_event("probe", src_ip, 0, dst_port, payload, f"redirect_to_{decision['service_type']}")
            return decision

        return decision

    def _is_scan(self, payload, port):
        # Simplified logic: If scanning rapid sequential ports (handled by stateful logic elsewhere)
        # or if payload is empty on a high port often implies scanning.
        # Here we just flag non-standard high ports as suspicious if payload is empty.
        if port > 1024 and not payload:
            return True
        return False

    def generate_dynamic_content(self, prompt, context="generic"):
        """
        Stub for LLM integration.
        """
        # TODO: Connect to Ollama/Llama 3
        responses = {
            "ssh_banner": "SSH-2.0-OpenSSH_8.2p1 Ubuntu-4ubuntu0.1",
            "mysql_banner": "5.7.31-0ubuntu0.18.04.1",
            "generic": "Access Denied"
        }
        return responses.get(context, "Unknown")
