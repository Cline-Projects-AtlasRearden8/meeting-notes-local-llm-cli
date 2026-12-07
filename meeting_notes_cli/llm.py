"""LLM client supporting Ollama and OpenAI-compatible endpoints."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional


class LLMClient:
    """Client for Ollama or OpenAI-compatible endpoints."""

    def __init__(
        self,
        endpoint: Optional[str] = None,
        model: Optional[str] = None,
        timeout: int = 120,
    ):
        self.endpoint = endpoint or os.getenv("OLLAMA_ENDPOINT", "http://localhost:11434")
        self.model = model or os.getenv("OLLAMA_MODEL", "llama3:8b")
        self.timeout = timeout

    def _post(self, path: str, payload: Dict[str, Any]) -> Any:
        import requests

        url = f"{self.endpoint}{path}"
        resp = requests.post(url, json=payload, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()

    def generate(self, prompt: str, system: Optional[str] = None) -> str:
        """Generate text from the LLM and return the response content."""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
        }
        if system:
            payload["system"] = system

        data = self._post("/api/generate", payload)
        return data.get("response", "")

    def chat(self, messages: list[dict[str, str]]) -> str:
        """Chat-style generation. Returns the assistant message content."""
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
        }

        data = self._post("/api/chat", payload)
        return data.get("message", {}).get("content", "")