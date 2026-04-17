from __future__ import annotations

from pathlib import Path


def parse_cli_vars(items: list[str] | None) -> dict[str, str]:
    values: dict[str, str] = {}
    for item in items or []:
        if "=" not in item:
            raise ValueError(
                f"Invalid template variable '{item}'. Expected the form key=value."
            )
        key, value = item.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError(f"Invalid template variable '{item}'. Key cannot be empty.")
        values[key] = value
    return values


def render_template(template_path: str | Path, variables: dict[str, str]) -> str:
    template = Path(template_path).read_text(encoding="utf-8")
    try:
        return template.format(**variables)
    except KeyError as exc:
        missing = exc.args[0]
        raise KeyError(
            f"Missing template variable '{missing}' for template {template_path}."
        ) from exc
