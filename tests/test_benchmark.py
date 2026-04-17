from vllm_workbench.benchmark import run_benchmark
from vllm_workbench.client import ChatResult


class FakeClient:
    def chat(self, prompt: str, system: str | None = None) -> ChatResult:
        return ChatResult(
            content=f"echo:{prompt}",
            prompt_tokens=4,
            completion_tokens=6,
            total_tokens=10,
            raw={},
        )


def test_run_benchmark() -> None:
    summary = run_benchmark(client=FakeClient(), prompt="hello", runs=2)
    assert len(summary.runs) == 2
    assert summary.average_latency >= 0
    assert summary.average_tokens_per_second is not None
