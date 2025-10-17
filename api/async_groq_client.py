# api/async_groq_client.py
"""
Async Groq client using httpx.
Supports mock mode (GROQ_MOCK=1) and real requests to Groq Responses API.
Provides:
- async def complete(prompt, model, max_tokens)
- async def complete_batch(prompts, model, max_tokens, concurrency)
"""
import os
import time
import asyncio
from typing import List, Dict, Any
import httpx

GROQ_BASE = os.getenv("GROQ_BASE_URL", "https://api.groq.com/v1")
GROQ_KEY = os.getenv("GROQ_API_KEY")
MOCK = os.getenv("GROQ_MOCK", "0") == "1"

class AsyncGroqClient:
    def __init__(self, api_key: str = None, base_url: str = None, mock: bool = None, timeout: int = 20):
        self.api_key = api_key or GROQ_KEY
        self.base_url = base_url or base_url or GROQ_BASE
        self.mock = mock if mock is not None else MOCK
        self.timeout = timeout
        self._client = httpx.AsyncClient(timeout=self.timeout)

    async def _post(self, payload: dict) -> Dict[str, Any]:
        """POST helper with headers."""
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        resp = await self._client.post(f"{self.base_url}/responses", json=payload, headers=headers)
        try:
            return resp.json()
        except Exception:
            return {"raw_text": resp.text}

    async def complete(self, prompt: str, model: str = "groq-1", max_tokens: int = 256) -> dict:
        """Single completion (async). Returns dict {text, latency_ms, raw}"""
        if self.mock:
            start = time.time()
            text = f"MOCKED: {prompt[:200]}..."
            latency = int((time.time() - start) * 1000)
            return {"text": text, "latency_ms": latency, "raw": {"mock": True}}
        if not self.api_key:
            raise RuntimeError("GROQ_API_KEY not set and mock not enabled.")
        payload = {"model": model, "input": prompt, "max_tokens": max_tokens}
        start = time.time()
        # Retry loop (simple)
        for attempt in range(3):
            try:
                data = await self._post(payload)
                latency = int((time.time() - start) * 1000)
                # best-effort text extraction
                text = ""
                if isinstance(data, dict):
                    if "output" in data and isinstance(data["output"], str):
                        text = data["output"]
                    elif "outputs" in data and isinstance(data.get("outputs"), list):
                        text = " ".join(str(o) for o in data["outputs"])
                    else:
                        text = str(data)[:2000]
                else:
                    text = str(data)[:2000]
                return {"text": text, "latency_ms": latency, "raw": data}
            except httpx.RequestError as e:
                if attempt < 2:
                    await asyncio.sleep(0.5 * (attempt + 1))
                    continue
                return {"text": "", "latency_ms": int((time.time() - start)*1000), "raw": {"error": str(e)}}

    async def complete_batch(self, prompts: List[Dict[str, Any]], model: str = "groq-1",
                             max_tokens: int = 256, concurrency: int = 4) -> List[Dict[str, Any]]:
        """
        prompts: list of dicts like {"id": "v1", "prompt": "..."}
        Returns list of results aligned to prompts order: {id, text, latency_ms, raw}
        """
        sem = asyncio.Semaphore(concurrency)
        results = [None] * len(prompts)

        async def _worker(idx: int, item: dict):
            async with sem:
                res = await self.complete(item["prompt"], model=model, max_tokens=max_tokens)
                results[idx] = {"id": item.get("id"), **res}

        tasks = [asyncio.create_task(_worker(i, p)) for i, p in enumerate(prompts)]
        await asyncio.gather(*tasks)
        return results

    async def close(self):
        await self._client.aclose()
