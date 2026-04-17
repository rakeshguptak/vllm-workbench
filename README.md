# vLLM Workbench

`vLLM Workbench` is a small Python CLI project for interacting with a running
vLLM server through the OpenAI-compatible HTTP API. It is designed as a clean
starting point for prompt iteration, lightweight benchmarking, and simple
developer workflows around self-hosted LLM inference.

The project does not bundle or launch vLLM itself. Instead, it assumes you
already have a vLLM server running and gives you a practical client layer on
top of it.

## Features

- Config-driven profiles for multiple vLLM endpoints
- `chat` command for direct prompt execution
- Template-driven prompts with `key=value` variable injection
- `bench` command for quick latency and throughput snapshots
- Small, readable Python codebase that is easy to extend
- Unit tests for the template and benchmark logic

## Use Cases

This project is useful when you want to:

- test prompts against a local or remote vLLM deployment
- compare response latency across models or server configs
- build a small internal tool on top of the OpenAI-compatible vLLM API
- create a base project before adding evals, retries, streaming, or a UI

## Project Structure

```text
vllm_workbench/
  examples/
    profiles.json
    prompts/
      summarize.txt
  src/
    vllm_workbench/
      __init__.py
      __main__.py
      benchmark.py
      cli.py
      client.py
      config.py
      templates.py
  tests/
    conftest.py
    test_benchmark.py
    test_templates.py
  pyproject.toml
  README.md
```

## Requirements

- Python 3.11 or newer
- A running vLLM server exposing the OpenAI-compatible API

Example vLLM serve command:

```bash
vllm serve Qwen/Qwen2.5-1.5B-Instruct --port 8000
```

That commonly exposes the API at:

```text
http://127.0.0.1:8000/v1
```

## Installation

Clone the repo and install it in editable mode:

```bash
pip install -e .
```

Install development dependencies:

```bash
pip install -e .[dev]
```

## Configuration

Profiles are defined in a JSON file. The included example is:

```json
{
  "profiles": {
    "local-qwen": {
      "base_url": "http://127.0.0.1:8000/v1",
      "model": "Qwen/Qwen2.5-1.5B-Instruct",
      "api_key": "EMPTY",
      "temperature": 0.2,
      "max_tokens": 256,
      "timeout": 60
    }
  }
}
```

Fields:

- `base_url`: Base URL for the vLLM OpenAI-compatible API
- `model`: Model name passed to the API request
- `api_key`: Bearer token value; many local vLLM setups use `EMPTY`
- `temperature`: Sampling temperature for generation
- `max_tokens`: Maximum completion length
- `timeout`: Request timeout in seconds

## Commands

### Chat with an inline prompt

```bash
vllm-workbench chat \
  --config examples/profiles.json \
  --profile local-qwen \
  --prompt "Explain speculative decoding in simple terms."
```

### Chat with a system prompt

```bash
vllm-workbench chat \
  --config examples/profiles.json \
  --profile local-qwen \
  --system "You are a concise infrastructure assistant." \
  --prompt "List three production risks when serving LLMs."
```

### Chat with a template file

Template file:

```text
Give a concise explanation of {topic} for {audience}.
Focus on practical details, tradeoffs, and deployment concerns.
```

Command:

```bash
vllm-workbench chat \
  --config examples/profiles.json \
  --profile local-qwen \
  --template examples/prompts/summarize.txt \
  --var topic=vLLM \
  --var audience="backend engineers"
```

### Benchmark a prompt

```bash
vllm-workbench bench \
  --config examples/profiles.json \
  --profile local-qwen \
  --prompt "Write five deployment tips for vLLM in production." \
  --runs 3
```

Example output:

```text
run 1: latency=0.842s total_tokens=132 throughput=156.77 tok/s
run 2: latency=0.799s total_tokens=128 throughput=160.20 tok/s
run 3: latency=0.821s total_tokens=130 throughput=158.34 tok/s

average latency=0.821s average throughput=158.44 tok/s
```

## Running Without Installation

If you do not want to install the package yet, you can run it from the repo
root by setting `PYTHONPATH=src`.

PowerShell:

```powershell
$env:PYTHONPATH="src"
python -m vllm_workbench --help
```

## Testing

Run the unit tests:

```bash
python -m pytest -q
```

Current verification status for this repository:

- unit tests pass locally
- CLI help command works
- no live vLLM integration test is included yet

## How It Works

### `config.py`

Loads a named profile from a JSON config file and normalizes typed values such
as temperature, token limits, and timeout.

### `client.py`

Implements a minimal vLLM client using `httpx` and sends requests to:

```text
{base_url}/chat/completions
```

Responses are normalized into a `ChatResult` dataclass so the CLI and benchmark
logic do not need to deal with raw JSON directly.

### `templates.py`

Parses repeated CLI `--var key=value` arguments and renders prompt templates
with standard Python `str.format(...)`.

### `benchmark.py`

Measures wall-clock request latency and computes a simple token throughput value
when the response includes usage metadata.

### `cli.py`

Provides the command-line interface and ties together config loading, prompt
resolution, request execution, and benchmark reporting.

## Limitations

- No streaming response support yet
- No retry or backoff logic
- No async concurrency for load generation
- No server health checks
- No structured evaluation datasets
- No built-in integration tests against a live endpoint

## Suggested Next Improvements

- add streaming token output
- support completions and embeddings endpoints
- add retry handling for transient HTTP failures
- support YAML config files and environment variable overrides
- add CSV or JSON benchmark export
- add integration tests with a mocked HTTP server
- add a web UI or Streamlit dashboard

## Development Notes

The project uses a `src/` layout. Tests add the `src` directory to `sys.path`
through `tests/conftest.py`, which keeps local test runs simple without
requiring installation first.

## License

No license file has been added yet. If you plan to share this publicly, add one
explicitly before wider distribution.
