# Paste the Groq client implementation here.
# Use the GroqClient code I provided earlier.
"""
Groq client wrapper.
Supports mock mode (for offline demo) and a live mode (requests to Groq Responses API).
"""
import os
import time
import json
import requests

class GroqClient:
    def __init__(self, api_key=None, base_url=None, mock=False, timeout=20):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.base_url = base_url or os.getenv("GROQ_BASE_URL", "https://api.groq.com/v1")
        self.mock = mock or (os.getenv("GROQ_MOCK", "0") == "1")
        self.timeout = timeout

    def complete(self, prompt, model="groq-1", max_tokens=256):
        """
        Core completion function.
        Returns dict: { "text": str, "latency_ms": int, "raw": dict (optional) }
        """
        if self.mock:
            start = time.time()
            # deterministic mocked response for demo purposes
            text = f"MOCKED: {prompt[:200]}..."
            latency = int((time.time() - start) * 1000)
            return {"text": text, "latency_ms": latency, "raw": {"mock": True}}
        if not self.api_key:
            raise RuntimeError("GROQ_API_KEY not set and mock not enabled.")
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": model,
            "input": prompt,
            "max_tokens": max_tokens
        }
        start = time.time()
        resp = requests.post(f"{self.base_url}/responses", json=payload, headers=headers, timeout=self.timeout)
        latency = int((time.time() - start) * 1000)
        try:
            data = resp.json()
        except Exception:
            data = {"error": resp.text}
        text = ""
        # Adapt to possible JSON shapes; adjust when using live Groq responses format
        if isinstance(data, dict):
            if "output" in data and isinstance(data["output"], str):
                text = data["output"]
            elif "outputs" in data and isinstance(data["outputs"], list):
                text = " ".join(str(o) for o in data["outputs"])
            else:
                text = json.dumps(data)[:1000]
        else:
            text = str(data)[:1000]
        return {"text": text, "latency_ms": latency, "raw": data}
