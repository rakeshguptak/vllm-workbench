from pathlib import Path

import pytest

from vllm_workbench.templates import parse_cli_vars, render_template


def test_parse_cli_vars() -> None:
    values = parse_cli_vars(["topic=vLLM", "audience=platform engineers"])
    assert values == {"topic": "vLLM", "audience": "platform engineers"}


def test_parse_cli_vars_rejects_invalid_item() -> None:
    with pytest.raises(ValueError):
        parse_cli_vars(["broken"])


def test_render_template(tmp_path: Path) -> None:
    template = tmp_path / "prompt.txt"
    template.write_text("Hello {name}", encoding="utf-8")
    result = render_template(template, {"name": "vLLM"})
    assert result == "Hello vLLM"
