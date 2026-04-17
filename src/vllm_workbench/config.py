from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class Profile:
    name: str
    base_url: str
    model: str
    api_key: str = "EMPTY"
    temperature: float = 0.2
    max_tokens: int = 256
    timeout: float = 60.0


def load_profile(config_path: str | Path, profile_name: str) -> Profile:
    path = Path(config_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    profiles = data.get("profiles", {})
    if profile_name not in profiles:
        available = ", ".join(sorted(profiles)) or "<none>"
        raise KeyError(
            f"Profile '{profile_name}' not found in {path}. Available profiles: {available}"
        )

    raw = profiles[profile_name]
    return Profile(
        name=profile_name,
        base_url=raw["base_url"].rstrip("/"),
        model=raw["model"],
        api_key=raw.get("api_key", "EMPTY"),
        temperature=float(raw.get("temperature", 0.2)),
        max_tokens=int(raw.get("max_tokens", 256)),
        timeout=float(raw.get("timeout", 60.0)),
    )
