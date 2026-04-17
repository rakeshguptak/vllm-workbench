from __future__ import annotations

from dataclasses import dataclass

import httpx

from vllm_workbench.config import Profile


@dataclass(slots=True)
class ChatResult:
    content: str
    prompt_tokens: int | None
    completion_tokens: int | None
    total_tokens: int | None
    raw: dict


class VLLMClient:
    def __init__(self, profile: Profile):
        self.profile = profile

    def chat(self, prompt: str, system: str | None = None) -> ChatResult:
        messages: list[dict[str, str]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.profile.model,
            "messages": messages,
            "temperature": self.profile.temperature,
            "max_tokens": self.profile.max_tokens,
        }

        headers = {
            "Authorization": f"Bearer {self.profile.api_key}",
            "Content-Type": "application/json",
        }

        response = httpx.post(
            f"{self.profile.base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=self.profile.timeout,
        )
        response.raise_for_status()
        data = response.json()

        usage = data.get("usage", {})
        choices = data.get("choices", [])
        if not choices:
            raise ValueError("Response did not include any choices.")

        message = choices[0].get("message", {})
        return ChatResult(
            content=message.get("content", "").strip(),
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
            total_tokens=usage.get("total_tokens"),
            raw=data,
        )
