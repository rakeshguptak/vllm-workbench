from __future__ import annotations

from dataclasses import dataclass
from statistics import mean
from time import perf_counter

from vllm_workbench.client import VLLMClient


@dataclass(slots=True)
class BenchmarkRun:
    latency_seconds: float
    total_tokens: int | None
    tokens_per_second: float | None


@dataclass(slots=True)
class BenchmarkSummary:
    runs: list[BenchmarkRun]

    @property
    def average_latency(self) -> float:
        return mean(run.latency_seconds for run in self.runs)

    @property
    def average_tokens_per_second(self) -> float | None:
        values = [run.tokens_per_second for run in self.runs if run.tokens_per_second]
        if not values:
            return None
        return mean(values)


def run_benchmark(
    client: VLLMClient,
    prompt: str,
    runs: int,
    system: str | None = None,
) -> BenchmarkSummary:
    if runs <= 0:
        raise ValueError("runs must be greater than 0")

    results: list[BenchmarkRun] = []
    for _ in range(runs):
        start = perf_counter()
        response = client.chat(prompt=prompt, system=system)
        latency = perf_counter() - start

        tokens_per_second = None
        if response.total_tokens and latency > 0:
            tokens_per_second = response.total_tokens / latency

        results.append(
            BenchmarkRun(
                latency_seconds=latency,
                total_tokens=response.total_tokens,
                tokens_per_second=tokens_per_second,
            )
        )

    return BenchmarkSummary(runs=results)
