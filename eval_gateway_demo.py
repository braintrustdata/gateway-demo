import os
import re
import time
from typing import Any

from braintrust import Eval
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

PROJECT_NAME = os.getenv("BRAINTRUST_PROJECT", "gateway-demo")
GATEWAY_BASE_URL = os.getenv(
    "BRAINTRUST_GATEWAY_BASE_URL", "https://gateway.braintrust.dev/v1"
)
BRAINTRUST_API_KEY = os.getenv("BRAINTRUST_API_KEY")

DEFAULT_MODEL_MATRIX = [
    "claude-sonnet-4-5",
    "claude-haiku-4-5",
    "gpt-5.1",
    "gpt-4o",
    "moonshotai/Kimi-K2.5",
    "openai/gpt-oss-120b",
]

DEMO_DATA = [
    {
        "input": "What is 25 * 4? Respond with only the number.",
        "expected": "100",
    },
    {
        "input": "Name one city in Japan. Respond with just the city name.",
        "expected": "tokyo",
    },
    {
        "input": "Write a five-word sentence about reliability.",
    },
]


def _models() -> list[str]:
    configured = os.getenv("GATEWAY_MODELS")
    if not configured:
        return DEFAULT_MODEL_MATRIX
    return [model.strip() for model in configured.split(",") if model.strip()]


def _experiment_name(model: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9]+", "-", model).strip("-").lower()
    return f"gateway-demo-{normalized}"


def _extract_text(output: Any) -> str:
    if isinstance(output, dict):
        text = output.get("text")
        if isinstance(text, str):
            return text
    return ""


def exact_match_scorer(input: str, output: dict, expected: str | None = None) -> float:
    if not expected:
        return 0.5
    actual = _extract_text(output).strip().lower()
    target = expected.strip().lower()
    return 1.0 if target in actual else 0.0


def non_empty_scorer(output: dict) -> float:
    return 1.0 if _extract_text(output).strip() else 0.0


def latency_scorer(metadata: dict | None = None) -> float:
    if not metadata:
        return 0.0
    latency_ms = metadata.get("latency_ms")
    if not isinstance(latency_ms, (int, float)):
        return 0.0
    if latency_ms <= 3000:
        return 1.0
    if latency_ms <= 7000:
        return 0.6
    return 0.2


def _build_task(client: OpenAI, model: str):
    def _task(input: str, hooks: Any = None) -> dict[str, str]:
        headers: dict[str, str] = {}
        if hooks and hasattr(hooks, "span") and hooks.span:
            headers["x-bt-parent"] = hooks.span.export()

        start = time.monotonic()
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a concise assistant. Follow the user's response format exactly.",
                },
                {
                    "role": "user",
                    "content": input,
                },
            ],
            extra_headers=headers,
        )
        latency_ms = (time.monotonic() - start) * 1000

        if hooks and hasattr(hooks, "metadata"):
            hooks.metadata.update(
                {
                    "model": model,
                    "gateway_base_url": GATEWAY_BASE_URL,
                    "latency_ms": latency_ms,
                    "response_id": getattr(response, "id", None),
                }
            )

        return {"text": response.choices[0].message.content or ""}

    return _task


def main() -> None:
    if not BRAINTRUST_API_KEY:
        raise RuntimeError("BRAINTRUST_API_KEY is required")

    client = OpenAI(
        api_key=BRAINTRUST_API_KEY,
        base_url=GATEWAY_BASE_URL,
    )

    for model in _models():
        Eval(
            PROJECT_NAME,
            experiment_name=_experiment_name(model),
            data=DEMO_DATA,  # type: ignore
            task=_build_task(client, model),
            scores=[  # type: ignore
                exact_match_scorer,
                non_empty_scorer,
                latency_scorer,
            ],
            metadata={
                "model": model,
                "gateway_base_url": GATEWAY_BASE_URL,
                "demo": "openai-client-gateway",
            },
        )


if __name__ == "__main__":
    main()
