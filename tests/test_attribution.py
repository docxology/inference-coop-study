"""Offline tests for OpenRouter serving-provider attribution.

The fixtures follow the documented shapes of a generation record, a chat completion
response with opt-in router metadata, and a model endpoint listing. They are synthetic;
no account data, keys or network access are involved.
"""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from icoop import attribution


def endpoints_payload() -> dict:
    return {
        "data": {
            "id": "z-ai/glm-5.3",
            "endpoints": [
                {
                    "provider_name": "ProviderA",
                    "tag": "a/fp8",
                    "quantization": "fp8",
                    "pricing": {"prompt": "0.000001", "completion": "0.000002", "input_cache_read": "0.0000002"},
                },
                {
                    "provider_name": "ProviderB",
                    "tag": "b/fp8",
                    "quantization": "fp8",
                    "pricing": {"prompt": "0.0000005", "completion": "0.000001", "input_cache_read": "0.0000001"},
                },
                {
                    "provider_name": "ProviderC",
                    "tag": "c/bf16",
                    "quantization": "bf16",
                    "pricing": {"prompt": "0.000001", "completion": "0.000002"},
                },
                {
                    "provider_name": "ProviderC",
                    "tag": "c/fp4",
                    "quantization": "fp4",
                    "pricing": {"prompt": "0.0000005", "completion": "0.000001"},
                },
            ],
        }
    }


def call_records() -> list[dict]:
    return [
        {
            "call_id": "1",
            "route": "openrouter/z-ai/glm-5.3",
            "generation": {
                "id": "gen-1",
                "model": "z-ai/glm-5.3",
                "provider_name": "ProviderA",
                "provider_responses": [
                    {"provider_name": "ProviderB", "status": 429},
                    {"provider_name": "ProviderA", "status": 200, "endpoint_id": "ep-a"},
                ],
                "tokens_prompt": 1000,
                "tokens_completion": 500,
                "native_tokens_cached": 200,
                "total_cost": 0.002,
                "cache_discount": 0.0001,
                "service_tier": "default",
            },
        },
        {
            "call_id": "2",
            "route": "openrouter/z-ai/glm-5.3",
            "response": {
                "id": "gen-2",
                "model": "z-ai/glm-5.3",
                "usage": {"prompt_tokens": 1000, "completion_tokens": 500, "cost": 0.001},
                "openrouter_metadata": {
                    "requested": "z-ai/glm-5.3",
                    "strategy": "direct",
                    "attempt": 1,
                    "is_byok": False,
                    "endpoints": {
                        "total": 4,
                        "available": [
                            {"provider": "ProviderB", "model": "z-ai/glm-5.3", "selected": True},
                            {"provider": "ProviderA", "model": "z-ai/glm-5.3", "selected": False},
                        ],
                    },
                    "attempts": [{"provider": "ProviderB", "model": "z-ai/glm-5.3", "status": 200}],
                },
            },
        },
        {
            "call_id": "3",
            "route": "openrouter/z-ai/glm-5.3",
            "generation": {
                "id": "gen-3",
                "model": "z-ai/glm-5.3",
                "provider_name": "ProviderA",
                "tokens_prompt": 100,
                "tokens_completion": 50,
                "total_cost": 0.0002,
            },
        },
        {
            "call_id": "4",
            "route": "openrouter/z-ai/glm-5.3",
            "response": {
                "id": "gen-4",
                "model": "z-ai/glm-5.3",
                "usage": {"prompt_tokens": 10, "completion_tokens": 5, "cost": 0.0001},
            },
        },
        {
            "call_id": "5",
            "route": "openrouter/z-ai/glm-5.3",
            "response": {
                "id": "gen-5",
                "model": "z-ai/glm-5.3",
                "provider": "ProviderC",
                "usage": {"prompt_tokens": 100, "completion_tokens": 50, "cost": 0.0002},
            },
        },
    ]


class TestExtract(unittest.TestCase):
    def test_generation_record_fields(self) -> None:
        call = attribution.extract_call(call_records()[0])
        self.assertEqual(call["provider_name"], "ProviderA")
        self.assertEqual(call["provider_source"], "generation")
        self.assertEqual(call["generation_id"], "gen-1")
        self.assertEqual(call["prompt_tokens"], 1000)
        self.assertEqual(call["completion_tokens"], 500)
        self.assertEqual(call["cached_tokens"], 200)
        self.assertAlmostEqual(call["cost_usd"], 0.002)
        self.assertAlmostEqual(call["cache_discount_usd"], 0.0001)
        self.assertEqual(call["attempt_count"], 2)
        self.assertTrue(call["fallback"])
        self.assertEqual([a["status"] for a in call["attempts"]], [429, 200])
        self.assertEqual(call["endpoint_id"], "ep-a")

    def test_router_metadata_selected_provider(self) -> None:
        call = attribution.extract_call(call_records()[1])
        self.assertEqual(call["provider_name"], "ProviderB")
        self.assertEqual(call["provider_source"], "openrouter_metadata")
        self.assertEqual(call["generation_id"], "gen-2")
        self.assertEqual(call["attempt_count"], 1)
        self.assertFalse(call["fallback"])
        self.assertEqual(call["selected_candidates"], ["ProviderB"])
        self.assertEqual([item["provider"] for item in call["available_providers"]], ["ProviderB", "ProviderA"])

    def test_generation_id_from_header_and_top_level_data(self) -> None:
        record = {
            "headers": {"X-Generation-Id": "gen-header-1"},
            "data": {"provider_name": "ProviderA", "tokens_prompt": 10, "tokens_completion": 5, "total_cost": 0.01},
        }
        call = attribution.extract_call(record)
        self.assertEqual(call["generation_id"], "gen-header-1")
        self.assertEqual(call["provider_name"], "ProviderA")
        self.assertEqual(call["provider_source"], "generation")

    def test_unattributed_record(self) -> None:
        call = attribution.extract_call(call_records()[3])
        self.assertIsNone(call["provider_name"])
        self.assertEqual(call["attempt_count"], 0)
        self.assertFalse(call["fallback"])

    def test_harness_record_with_provider_turns(self) -> None:
        record = {
            "side": "openrouter", "model": "openrouter/z-ai/glm-5.3", "route": "openrouter/z-ai/glm-5.3",
            "ok": True, "cost_usd": 0.001, "input_tokens": 1000, "output_tokens": 500,
            "cache_read_tokens": 0, "cache_write_tokens": 0, "upstream_provider": "ProviderA",
            "response_id": "gen-harness-1",
            "provider_turns": [
                {"turn": 0, "upstream_provider": "ProviderB", "response_id": "gen-a", "cost_usd": 0.0004},
                {"turn": 1, "upstream_provider": "ProviderA", "response_id": "gen-harness-1", "cost_usd": 0.0006},
            ],
        }
        call = attribution.extract_call(record)
        self.assertEqual(call["provider_name"], "ProviderA")
        self.assertEqual(call["provider_source"], "harness")
        self.assertEqual(call["generation_id"], "gen-harness-1")
        self.assertEqual(call["prompt_tokens"], 1000)
        self.assertEqual(call["completion_tokens"], 500)
        self.assertAlmostEqual(call["cost_usd"], 0.001)


class TestCatalog(unittest.TestCase):
    def test_match_and_list_cost_with_cache_read(self) -> None:
        catalog = attribution.EndpointCatalog.from_payload(endpoints_payload())
        match = catalog.match("openrouter/z-ai/glm-5.3", "ProviderA")
        self.assertTrue(match["resolved"])
        self.assertEqual(match["quantization"], "fp8")
        cost = attribution.list_cost_usd(match["pricing"], 1000, 500, 200)
        self.assertAlmostEqual(cost, 0.00184)

    def test_provider_with_different_prices_is_unresolved(self) -> None:
        catalog = attribution.EndpointCatalog.from_payload(endpoints_payload())
        match = catalog.match("z-ai/glm-5.3", "ProviderC")
        self.assertFalse(match["resolved"])
        self.assertEqual(match["quantization"], "mixed")
        self.assertEqual(len(match["candidates"]), 2)

    def test_tag_and_unique_price_candidates_resolve(self) -> None:
        catalog = attribution.EndpointCatalog.from_payload(endpoints_payload())
        match = catalog.match("z-ai/glm-5.3", "ProviderC", endpoint_tag="c/fp4")
        self.assertTrue(match["resolved"])
        self.assertEqual(match["quantization"], "fp4")
        self.assertAlmostEqual(match["pricing"]["prompt"], 0.0000005)

    def test_map_and_list_payload_forms(self) -> None:
        by_map = attribution.EndpointCatalog.from_payload({"z-ai/glm-5.3": endpoints_payload()["data"]["endpoints"]})
        self.assertEqual(by_map.models(), ["z-ai/glm-5.3"])
        by_list = attribution.EndpointCatalog.from_payload([endpoints_payload()])
        self.assertEqual(by_list.models(), ["z-ai/glm-5.3"])

    def test_list_cost_without_cache_price_uses_prompt_price(self) -> None:
        pricing = {"prompt": 0.000001, "completion": 0.000002, "cache_read": None}
        self.assertAlmostEqual(attribution.list_cost_usd(pricing, 1000, 500, 300), 0.002)


class TestAnalyze(unittest.TestCase):
    def test_provider_shares_fallbacks_and_endpoint_paid(self) -> None:
        catalog = attribution.EndpointCatalog.from_payload(endpoints_payload())
        summary = attribution.analyze_calls(call_records(), catalog)
        self.assertEqual(summary["calls"], 5)
        self.assertEqual(summary["attributed"], 4)
        self.assertEqual(summary["unattributed"], 1)
        self.assertEqual(summary["fallback_calls"], 1)
        self.assertEqual(summary["attempts"], 5)
        self.assertEqual(summary["unresolved_endpoint_pricing_calls"], 1)
        providers = {row["provider_name"]: row for row in summary["providers"]}
        self.assertEqual([row["provider_name"] for row in summary["providers"]], ["ProviderA", "ProviderB", "ProviderC"])
        self.assertEqual(providers["ProviderA"]["calls"], 2)
        self.assertEqual(providers["ProviderA"]["call_share"], 0.5)
        self.assertEqual(providers["ProviderA"]["fallback_calls"], 1)
        self.assertEqual(providers["ProviderA"]["attempts"], 3)
        self.assertEqual(providers["ProviderA"]["quantizations"], {"fp8": 2})
        self.assertEqual(providers["ProviderA"]["paid_vs_endpoint_list"]["calls"], 2)
        self.assertAlmostEqual(providers["ProviderA"]["paid_vs_endpoint_list"]["median"],
                               (1.0 + 0.002 / 0.00184) / 2, delta=1e-6)
        self.assertEqual(providers["ProviderB"]["paid_vs_endpoint_list"]["median"], 1.0)
        self.assertEqual(providers["ProviderC"]["paid_vs_endpoint_list"]["calls"], 0)
        self.assertEqual(providers["ProviderC"]["quantizations"], {"unknown": 1})
        self.assertAlmostEqual(providers["ProviderA"]["cost_usd"], 0.0022)
        self.assertAlmostEqual(providers["ProviderA"]["cost_share"], 0.0022 / 0.0034, delta=1e-6)
        self.assertEqual(summary["paid_vs_endpoint_list"]["calls"], 3)
        self.assertEqual(summary["paid_vs_endpoint_list"]["median"], 1.0)
        self.assertEqual(summary["models"]["z-ai/glm-5.3"], {"ProviderA": 2, "ProviderB": 1, "ProviderC": 1})

    def test_without_catalog_still_reports_provider_mix(self) -> None:
        summary = attribution.analyze_calls(call_records())
        self.assertEqual(summary["attributed"], 4)
        self.assertEqual(summary["paid_vs_endpoint_list"]["calls"], 0)
        self.assertNotIn("unresolved_endpoint_pricing_calls", summary)
        self.assertEqual(sum(row["call_share"] for row in summary["providers"]), 1.0)


class TestCli(unittest.TestCase):
    def test_cli_reads_jsonl_and_writes_summary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            calls = root / "calls.jsonl"
            calls.write_text("\n".join(json.dumps(record) for record in call_records()) + "\n", encoding="utf-8")
            endpoints = root / "endpoints.json"
            endpoints.write_text(json.dumps(endpoints_payload()), encoding="utf-8")
            out = root / "summary.json"
            self.assertEqual(attribution.main(["--calls", str(calls), "--endpoints", str(endpoints), "--out", str(out)]), 0)
            summary = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(summary["attributed"], 4)
            self.assertEqual(summary["providers"][0]["provider_name"], "ProviderA")

    def test_cli_accepts_json_array_and_prints_stdout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            calls = Path(tmp) / "calls.json"
            calls.write_text(json.dumps(call_records()), encoding="utf-8")
            stream = io.StringIO()
            with contextlib.redirect_stdout(stream):
                self.assertEqual(attribution.main(["--calls", str(calls)]), 0)
            self.assertEqual(json.loads(stream.getvalue())["calls"], 5)

    def test_cli_reports_missing_file(self) -> None:
        stream = io.StringIO()
        with contextlib.redirect_stderr(stream):
            self.assertEqual(attribution.main(["--calls", "/no/such/calls.jsonl"]), 2)
        self.assertIn("icoop attribution:", stream.getvalue())


if __name__ == "__main__":
    unittest.main()
