"""Unit tests for pipeline.llm (env loader, disk cache, pricing, OpenAI provider)."""

from __future__ import annotations

import json
from types import SimpleNamespace

import httpx
import pytest

from pipeline.llm import (
    DiskCache,
    LLMError,
    OpenAIProvider,
    TokenUsage,
    estimate_cost_usd,
    load_dotenv,
)


def test_load_dotenv_sets_missing_vars_without_overwriting(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        '# comment\nOPENAI_API_KEY="from-file"\nexport OPENAI_BASE_URL=\'https://proxy.example/v1\'\nEXISTING=new\n',
        encoding="utf-8",
    )
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    monkeypatch.setenv("EXISTING", "keep-me")

    load_dotenv(env_file)
    assert httpx.URL(OpenAIProvider().base_url).host == "proxy.example"
    import os

    assert os.environ["OPENAI_API_KEY"] == "from-file"
    assert os.environ["EXISTING"] == "keep-me"


def test_disk_cache_isolates_by_model_and_prompt_version(tmp_path):
    cache = DiskCache(tmp_path)
    assert cache.get("gpt-6-luna", "v1", "abc") is None
    cache.set("gpt-6-luna", "v1", "abc", {"data": {"changes": []}})
    assert cache.get("gpt-6-luna", "v1", "abc") == {"data": {"changes": []}}
    assert cache.get("gpt-6-luna", "v2", "abc") is None
    assert cache.get("gpt-5-mini", "v1", "abc") is None


def test_estimate_cost_matches_exact_and_snapshot_models():
    usage = TokenUsage(input_tokens=1_000_000, cached_input_tokens=500_000, output_tokens=1_000_000)
    # gpt-6-luna: 0.5M*0.10 + 0.5M*0.01 + 1M*0.50 = 0.05 + 0.005 + 0.50 = 0.555
    assert estimate_cost_usd("gpt-6-luna", usage) == pytest.approx(0.555)
    assert estimate_cost_usd("gpt-5-mini-2025-08-07", usage) == pytest.approx(2.1375)
    assert estimate_cost_usd("unknown-model", usage) == 0.0


def test_openai_provider_builds_strict_schema_and_parses_usage(monkeypatch):
    captured = {}

    class FakeResponse:
        status_code = 200
        headers: dict[str, str] = {}
        text = ""

        def json(self):
            return {
                "model": "gpt-6-luna-2026-10-01",
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": json.dumps({"changes": [{"title": "ok"}]})},
                    }
                ],
                "usage": {
                    "prompt_tokens": 1200,
                    "completion_tokens": 300,
                    "prompt_tokens_details": {"cached_tokens": 1000},
                    "completion_tokens_details": {"reasoning_tokens": 40},
                },
            }

    def fake_post(url, headers, json, timeout):
        captured.update({"url": url, "headers": headers, "payload": json})
        return FakeResponse()

    monkeypatch.setattr("pipeline.llm.provider.httpx.post", fake_post)
    provider = OpenAIProvider(api_key="test-key", base_url="https://api.example/v1/")
    res = provider.complete_json(
        model="gpt-6-luna",
        system="sys",
        user="usr",
        schema_name="test_schema",
        schema={"type": "object", "properties": {}, "required": [], "additionalProperties": False},
        reasoning_effort="low",
    )

    assert captured["url"] == "https://api.example/v1/chat/completions"
    assert "temperature" not in captured["payload"]
    assert captured["payload"]["reasoning_effort"] == "low"
    assert captured["payload"]["response_format"]["json_schema"]["strict"] is True
    assert res.resolved_model == "gpt-6-luna-2026-10-01"
    assert res.data == {"changes": [{"title": "ok"}]}
    assert res.usage == TokenUsage(1200, 1000, 300, 40)


def test_openai_provider_retries_on_429_and_rejects_truncation(monkeypatch):
    attempts = {"n": 0}

    class FakeResponse:
        def __init__(self, code, payload):
            self.status_code = code
            self._payload = payload
            self.headers = {}
            self.request = SimpleNamespace()
            self.text = json.dumps(payload)

        def json(self):
            return self._payload

    def fake_post(url, headers, json, timeout):
        attempts["n"] += 1
        if attempts["n"] == 1:
            return FakeResponse(429, {"error": "rate limit"})
        return FakeResponse(
            200,
            {"choices": [{"finish_reason": "length", "message": {"content": '{"changes":['}}]},
        )

    monkeypatch.setattr("pipeline.llm.provider.httpx.post", fake_post)
    monkeypatch.setattr("pipeline.llm.provider.time.sleep", lambda _: None)
    provider = OpenAIProvider(api_key="test-key", max_retries=2)
    with pytest.raises(LLMError, match="max_completion_tokens"):
        provider.complete_json(model="gpt-4.1-mini", system="s", user="u", schema_name="s", schema={})
    assert attempts["n"] == 2
