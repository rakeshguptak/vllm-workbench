from __future__ import annotations

import argparse
from pathlib import Path

from vllm_workbench.benchmark import run_benchmark
from vllm_workbench.client import VLLMClient
from vllm_workbench.config import load_profile
from vllm_workbench.templates import parse_cli_vars, render_template


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="vllm-workbench",
        description="A small CLI for interacting with vLLM OpenAI-compatible servers.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    chat_parser = subparsers.add_parser("chat", help="Send a chat completion request.")
    _add_common_profile_args(chat_parser)
    chat_parser.add_argument("--prompt", help="Inline prompt text.")
    chat_parser.add_argument("--template", help="Path to a prompt template file.")
    chat_parser.add_argument(
        "--var",
        action="append",
        dest="template_vars",
        help="Template variable in key=value format. Repeat as needed.",
    )
    chat_parser.add_argument("--system", help="Optional system prompt.")

    bench_parser = subparsers.add_parser("bench", help="Benchmark repeated chat requests.")
    _add_common_profile_args(bench_parser)
    bench_parser.add_argument("--prompt", required=True, help="Prompt text to benchmark.")
    bench_parser.add_argument("--system", help="Optional system prompt.")
    bench_parser.add_argument("--runs", type=int, default=3, help="Number of benchmark runs.")

    return parser


def _add_common_profile_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--config",
        type=Path,
        required=True,
        help="Path to the JSON config file containing endpoint profiles.",
    )
    parser.add_argument("--profile", required=True, help="Profile name from the config file.")


def _resolve_prompt(args: argparse.Namespace) -> str:
    if args.prompt:
        return args.prompt
    if args.template:
        variables = parse_cli_vars(args.template_vars)
        return render_template(args.template, variables)
    raise ValueError("Provide either --prompt or --template.")


def handle_chat(args: argparse.Namespace) -> int:
    profile = load_profile(args.config, args.profile)
    client = VLLMClient(profile)
    prompt = _resolve_prompt(args)
    result = client.chat(prompt=prompt, system=args.system)
    print(result.content)
    if result.total_tokens is not None:
        print(
            f"\n[usage] prompt={result.prompt_tokens} completion={result.completion_tokens} total={result.total_tokens}"
        )
    return 0


def handle_bench(args: argparse.Namespace) -> int:
    profile = load_profile(args.config, args.profile)
    client = VLLMClient(profile)
    summary = run_benchmark(
        client=client,
        prompt=args.prompt,
        runs=args.runs,
        system=args.system,
    )

    for index, run in enumerate(summary.runs, start=1):
        tps = (
            f"{run.tokens_per_second:.2f} tok/s"
            if run.tokens_per_second is not None
            else "n/a"
        )
        print(
            f"run {index}: latency={run.latency_seconds:.3f}s total_tokens={run.total_tokens} throughput={tps}"
        )

    avg_tps = (
        f"{summary.average_tokens_per_second:.2f} tok/s"
        if summary.average_tokens_per_second is not None
        else "n/a"
    )
    print(
        f"\naverage latency={summary.average_latency:.3f}s average throughput={avg_tps}"
    )
    return 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "chat":
        return handle_chat(args)
    if args.command == "bench":
        return handle_bench(args)
    parser.error(f"Unsupported command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
