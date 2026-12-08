"""Provider abstraction and OpenAI client for ChronoLog LLM stages.

Uses ``httpx`` directly so the dependency surface stays minimal. Supports
Structured Outputs (strict JSON Schema), retries with backoff, token/cost
accounting, and optional custom ``OPENAI_BASE_URL``.
"""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field
from typing import Any, Protocol

import httpx

from pipeline.llm.env import load_dotenv

DEFAULT_OPENAI_BASE_URL = "https://api.openai.com/v1"

# Reference list pricing in USD per 1M tokens: (input, cached_input, output).
# Update when OpenAI adjusts published rates; unknown models estimate $0.00.
MODEL_PRICING_PER_M: dict[str, tuple[float, float, float]] = {
    "gpt-6-luna": (0.10, 0.01, 0.50),
    "gpt-6.1-terra": (1.00, 0.10, 5.00),
    "gpt-6.2-sol": (2.00, 0.20, 10.00),
    "gpt-6.2-astra": (8.00, 0.40, 40.00),
    "gpt-5.4-nano": (0.20, 0.02, 1.25),
    "gpt-5.4-mini": (0.75, 0.075, 4.50),
    "gpt-5-nano": (0.05, 0.005, 0.40),
    "gpt-5-mini": (0.25, 0.025, 2.00),
    "gpt-5": (1.25, 0.125, 10.00),
    "gpt-4.1-nano": (0.10, 0.025, 0.40),
    "gpt-4.1-mini": (0.40, 0.10, 1.60),
    "gpt-4.1": (2.00, 0.50, 8.00),
    "gpt-4o-mini": (0.15, 0.075, 0.60),
    "gpt-4o": (2.50, 1.25, 10.00),
}


@dataclass(frozen=True)
class TokenUsage:
    input_tokens: int = 0
    cached_input_tokens: int = 0
    output_tokens: int = 0
    reasoning_tokens: int = 0

    def to_dict(self) -> dict[str, int]:
        return {
            "input_tokens": self.input_tokens,
            "cached_input_tokens": self.cached_input_tokens,
            "output_tokens": self.output_tokens,
            "reasoning_tokens": self.reasoning_tokens,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "TokenUsage":
        if not data:
            return cls()
        return cls(
            input_tokens=int(data.get("input_tokens", 0)),
            cached_input_tokens=int(data.get("cached_input_tokens", 0)),
            output_tokens=int(data.get("output_tokens", 0)),
            reasoning_tokens=int(data.get("reasoning_tokens", 0)),
        )


def estimate_cost_usd(model: str, usage: TokenUsage) -> float:
    """Estimate USD cost using prefix-matched reference list rates."""
    rates = MODEL_PRICING_PER_M.get(model)
    if rates is None:
        # Match dated snapshots like gpt-5-mini-2025-08-07 to their base model.
        for base in sorted(MODEL_PRICING_PER_M, key=len, reverse=True):
            if model.startswith(base + "-"):
                rates = MODEL_PRICING_PER_M[base]
                break
    if rates is None:
        return 0.0
    in_rate, cached_rate, out_rate = rates
    uncached = max(0, usage.input_tokens - usage.cached_input_tokens)
    return (
        uncached * in_rate
        + usage.cached_input_tokens * cached_rate
        + usage.output_tokens * out_rate
    ) / 1_000_000.0


@dataclass(frozen=True)
class LLMResponse:
    model: str
    resolved_model: str
    data: dict[str, Any]
    usage: TokenUsage = field(default_factory=TokenUsage)
    latency_ms: int = 0
    cached: bool = False


class LLMError(RuntimeError):
    pass


class LLMProvider(Protocol):
    def complete_json(
        self,
        *,
        model: str,
        system: str,
        user: str,
        schema_name: str,
        schema: dict[str, Any],
        max_output_tokens: int = 16384,
        reasoning_effort: str | None = None,
    ) -> LLMResponse: ...


def _is_reasoning_family(model: str) -> bool:
    return model.startswith(("o1", "o3", "o4", "gpt-5", "gpt-6"))


class OpenAIProvider:
    """OpenAI Chat Completions provider with strict Structured Outputs."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 180.0,
        max_retries: int = 5,
    ) -> None:
        load_dotenv()
        self._api_key = (api_key or os.environ.get("OPENAI_API_KEY") or "").strip()
        if not self._api_key:
            raise LLMError("OPENAI_API_KEY is not set (checked environment and .env)")
        raw_base = (base_url or os.environ.get("OPENAI_BASE_URL") or DEFAULT_OPENAI_BASE_URL).strip()
        self.base_url = raw_base.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

    def list_models(self) -> list[str]:
        response = httpx.get(
            f"{self.base_url}/models",
            headers={"Authorization": f"Bearer {self._api_key}"},
            timeout=30.0,
        )
        response.raise_for_status()
        items = response.json().get("data") or []
        return sorted(item["id"] for item in items if isinstance(item, dict) and item.get("id"))

    def _post_with_retries(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        last_error: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                response = httpx.post(url, headers=self._headers(), json=payload, timeout=self.timeout)
                if response.status_code in {429, 500, 502, 503, 504}:
                    raise httpx.HTTPStatusError(
                        f"HTTP {response.status_code}", request=response.request, response=response
                    )
                if response.status_code >= 400:
                    detail = response.text[:400]
                    raise LLMError(f"OpenAI API error {response.status_code}: {detail}")
                return response.json()
            except (httpx.TransportError, httpx.HTTPStatusError) as exc:
                last_error = exc
                if attempt >= self.max_retries:
                    break
                retry_after = None
                if isinstance(exc, httpx.HTTPStatusError) and exc.response is not None:
                    raw_ra = exc.response.headers.get("retry-after")
                    if raw_ra and raw_ra.isdigit():
                        retry_after = min(int(raw_ra), 30)
                time.sleep(retry_after if retry_after is not None else min(2 ** (attempt + 1), 20))
        raise LLMError(f"OpenAI request failed after {self.max_retries + 1} attempts: {last_error}")

    def complete_json(
        self,
        *,
        model: str,
        system: str,
        user: str,
        schema_name: str,
        schema: dict[str, Any],
        max_output_tokens: int = 16384,
        reasoning_effort: str | None = None,
    ) -> LLMResponse:
        payload: dict[str, Any] = {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": schema_name,
                    "strict": True,
                    "schema": schema,
                },
            },
            "max_completion_tokens": max_output_tokens,
        }
        if not _is_reasoning_family(model):
            payload["temperature"] = 0
        elif reasoning_effort:
            payload["reasoning_effort"] = reasoning_effort

        t0 = time.monotonic()
        body = self._post_with_retries("/chat/completions", payload)
        elapsed_ms = int((time.monotonic() - t0) * 1000)

        choices = body.get("choices") or []
        if not choices:
            raise LLMError("OpenAI returned no choices")
        choice = choices[0]
        message = choice.get("message") or {}
        if message.get("refusal"):
            raise LLMError(f"Model refused request: {message['refusal']}")
        if choice.get("finish_reason") == "length":
            raise LLMError("Model output hit max_completion_tokens limit")
        raw_content = message.get("content")
        if not isinstance(raw_content, str) or not raw_content.strip():
            raise LLMError(f"Model returned empty content (finish_reason={choice.get('finish_reason')})")
        try:
            parsed = json.loads(raw_content)
        except json.JSONDecodeError as exc:
            raise LLMError(f"Model returned invalid JSON: {exc}") from exc
        if not isinstance(parsed, dict):
            raise LLMError("Expected a top-level JSON object")

        raw_usage = body.get("usage") or {}
        prompt_details = raw_usage.get("prompt_tokens_details") or {}
        completion_details = raw_usage.get("completion_tokens_details") or {}
        usage = TokenUsage(
            input_tokens=int(raw_usage.get("prompt_tokens", 0)),
            cached_input_tokens=int(prompt_details.get("cached_tokens", 0)),
            output_tokens=int(raw_usage.get("completion_tokens", 0)),
            reasoning_tokens=int(completion_details.get("reasoning_tokens", 0)),
        )
        return LLMResponse(
            model=model,
            resolved_model=str(body.get("model") or model),
            data=parsed,
            usage=usage,
            latency_ms=elapsed_ms,
            cached=False,
        )
