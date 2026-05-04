from __future__ import annotations

import json
import os
import urllib.error
import urllib.request


class OptionalLLMAdapter:
    def __init__(self) -> None:
        self.enabled = os.getenv("AGENT_LLM_ENABLED", "false").lower() == "true"
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        self.api_key = os.getenv("OPENAI_API_KEY", "")

    def summarize(self, prompt: str) -> str:
        if not self.enabled:
            return "LLM disabled. Using deterministic planner output."
        if not self.api_key:
            return "LLM requested but OPENAI_API_KEY is missing; fallback to deterministic output."

        url = f"{self.base_url.rstrip('/')}/responses"
        body = {
            "model": self.model,
            "input": prompt,
            "max_output_tokens": 180,
        }
        req = urllib.request.Request(
            url=url,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as response:  # noqa: S310
                raw = response.read().decode("utf-8")
            payload = json.loads(raw)
            output = payload.get("output", [])
            texts: list[str] = []
            for item in output:
                if item.get("type") != "message":
                    continue
                for content in item.get("content", []):
                    if content.get("type") == "output_text":
                        texts.append(content.get("text", ""))
            return " ".join(texts).strip() or "LLM returned empty summary."
        except urllib.error.URLError as exc:
            return f"LLM call failed: {exc}"
