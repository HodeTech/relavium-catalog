import json
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path

from check_public_inventory import SOURCES, capture, endpoint_issues, listing_changes, review
from compare_catalog import CatalogError


class PublicInventoryTest(unittest.TestCase):
    def test_endpoints_must_support_parallel_calls_and_tools_together(self):
        active = {"status": 0, "context_length": 2048, "supports_implicit_caching": False,
                  "supported_parameters": ["tools", "parallel_tool_calls"]}
        row = {"id": "a/b", "capabilities": {"tools": True, "parallel_tools": True},
               "routing": {"activeEndpoints": 2, "toolEndpoints": 1, "parallelToolEndpoints": 1,
                           "structuredEndpoints": 0, "implicitEndpoints": 0, "evidence_ref": "ref",
                           "minContext": 1024, "maxContext": 2048}}
        other = {**active, "context_length": 1024, "supported_parameters": ["parallel_tool_calls"]}
        data = {"id": "a/b", "endpoints": [active, other, {**active, "status": -1}]}
        self.assertEqual(endpoint_issues(row, data), [])
        for change in ({"supported_parameters": ["tools"]}, {"context_length": 4096},
                       {"context_length": True}, {"supports_implicit_caching": None},
                       {"supported_parameters": "tools"}, {"status": False}):
            with self.subTest(change=change):
                data["endpoints"][0] = {**active, **change}
                self.assertIn("endpoint_coverage", endpoint_issues(row, data))

    def test_listing_changes_preserve_exact_variants_and_aliases(self):
        self.assertEqual(listing_changes({"a/b": {}, "a/b:free": {}},
                                         {"a/b": {"new": True}, "~a/b-latest": {}, "a/b:batch": {}}),
                         {"added": ["a/b:batch", "~a/b-latest"], "removed": ["a/b:free"]})

    def test_partial_cache_counts_only_active_endpoints_and_requires_explicit_flags(self):
        row = {"id": "a/b", "capabilities": {}, "cache": {"status": "advertised", "mode": "endpoint_dependent",
                                                          "implicitEndpoints": 1, "activeEndpoints": 2}}
        healthy = {"status": 0, "supports_implicit_caching": True}
        data = {"id": row["id"], "endpoints": [healthy, {**healthy, "status": -1},
                                               {**healthy, "supports_implicit_caching": False}]}
        self.assertEqual(endpoint_issues(row, data), [])
        for replacement in (healthy, {"status": 0}, {"status": 0, "supports_implicit_caching": 0},
                            {**healthy, "status": -1}):
            data["endpoints"][-1] = replacement
            self.assertEqual(endpoint_issues(row, data), ["implicit_caching"])

    def test_routed_daily_prices_check_fallback_bounds_and_each_rate(self):
        def quote(scope, value):
            return {"scope": scope, "unit": "USD", "rates": [{"meter": "input_tokens", "quantity_unit": "tokens",
                                                              "amount": value, "per": 1000000}]}
        row = {"capabilities": {}, "limits": {"context_tokens": 4096, "max_output_tokens": 2048},
               "price_observations": [quote("Daily 15:00–01:00 UTC", "1"), quote("Daily 01:00–15:00 UTC", "2")]}
        windows = [{"utc_start": 1500, "utc_end": 100, "prompt": "0.000001"},
                   {"utc_start": 100, "utc_end": 1500, "prompt": "0.000002"}]
        live = {"architecture": {"input_modalities": ["text"]}, "supported_parameters": [],
                "context_length": 4096, "top_provider": {"max_completion_tokens": 2048},
                "pricing": {"prompt": "0.000001", "overrides": windows}}
        self.assertEqual(review("openrouter", row, live)[1], [])
        live["pricing"]["prompt"] = "0"
        self.assertEqual(review("openrouter", row, live)[1], ["input_tokens"])
        live["pricing"]["prompt"] = "0.000001"
        windows[1].update(utc_start=200, prompt="0.000003", min_prompt_tokens=5)
        self.assertEqual(review("openrouter", row, live)[1], ["windows", "cutoff", "input_tokens"])
        windows.pop()
        self.assertEqual(review("openrouter", row, live)[1], ["windows"])

    def test_routed_offers_need_an_active_endpoint_and_consistent_cache_claim(self):
        row = {"id": "vendor/model", "capabilities": {"tools": True}, "cache": {"status": "advertised"}}
        healthy = {"status": 0, "supports_implicit_caching": True, "supported_parameters": ["tools"]}
        def issues(*endpoints):
            return endpoint_issues(row, {"id": row["id"], "endpoints": list(endpoints)})
        self.assertEqual(issues(healthy), [])
        self.assertEqual(issues(), ["missing_endpoints"])
        self.assertEqual(issues({**healthy, "status": False}), ["endpoint_status"])
        self.assertEqual(issues({**healthy, "status": -5}, {**healthy, "supported_parameters": []}), ["endpoint_tools"])
        self.assertEqual(issues(healthy, {**healthy, "supports_implicit_caching": False}), ["implicit_caching"])
        self.assertEqual(endpoint_issues(row, {"id": "vendor/other", "endpoints": [healthy]}), ["endpoint_identity"])
        # A routed API can implement caching even when its upstream flags are false.
        row["cache"] = {"mode": "automatic_and_explicit", "evidence_ref": "gateway-docs"}
        self.assertEqual(issues({**healthy, "supports_implicit_caching": False}), [])

    def test_routed_defaults_and_effort_selector_are_independent_of_token_budgets(self):
        row = {"capabilities": {"reasoning": True}, "limits": {"context_tokens": 4096, "max_output_tokens": 2048},
               "reasoning": {"status": "no_effort_control", "mandatory": False, "defaultEnabled": True,
                             "supportsTokenBudget": True},
               "price_observations": [{"unit": "USD", "rates": []}]}
        live = {"architecture": {"input_modalities": ["text"]}, "supported_parameters": ["reasoning"],
                "context_length": 4096, "top_provider": {"max_completion_tokens": 2048}, "pricing": {},
                "reasoning": {"mandatory": False, "default_enabled": True, "supports_max_tokens": True}}
        self.assertEqual(review("openrouter", row, live)[1], [])
        live["reasoning"].update(supported_efforts=None, mandatory=True, default_enabled=False, default_effort="high")
        del live["reasoning"]["supports_max_tokens"]
        self.assertEqual(review("openrouter", row, live)[1],
                         ["efforts", "mandatory", "default_enabled", "default_effort", "supports_max_tokens"])

    def test_duplicate_ids_do_not_hide_a_different_record(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / sha256(SOURCES["evren"][0].encode()).hexdigest()
            path.write_text(json.dumps({"models": [{"api_name": "a"}, {"api_name": "a"}]}))
            with self.assertRaises(CatalogError):
                capture(root, "evren")

    def test_deepinfra_context_and_base_token_rates_are_exact(self):
        row = {"capabilities": {"tools": True}, "limits": {"context_tokens": 4096},
               "price_observations": [{"unit": "USD", "rates": [{"quantity_unit": "tokens", "meter": side + "_tokens", "amount": "1.23", "per": 1000000}
                                                 for side in ("input", "output")]}]}
        remote = {"tags": ["tools"], "max_tokens": 4096,
                  "pricing": {"cents_per_input_token": "0.000123", "cents_per_output_token": "0.000123"}}
        self.assertEqual(review("deepinfra", row, remote)[1], [])
        remote["pricing"]["rate_per_input_token_cached"] = "0.33333333"
        self.assertEqual(review("deepinfra", row, remote)[1], ["cache_read_tokens"])
        rates = row["price_observations"][0]["rates"]
        rates.append({**rates[0], "meter": "cache_read_tokens", "amount": "0.41"})
        self.assertEqual(review("deepinfra", row, remote)[1], [])
        rates[-1]["amount"] = "0.42"
        self.assertEqual(review("deepinfra", row, remote)[1], ["cache_read_tokens"])
        del remote["pricing"]["rate_per_input_token_cached"]
        self.assertEqual(review("deepinfra", row, remote)[1], ["cache_read_tokens"])
        rates.pop()
        row["price_observations"][0]["unit"] = "evren:CR"
        row["price_observations"][0]["rates"][0]["quantity_unit"] = "requests"
        self.assertEqual(review("deepinfra", row, remote)[1], ["currency", "quantity"])
        row["price_observations"][0]["unit"] = "USD"
        row["price_observations"][0]["rates"][0]["quantity_unit"] = "tokens"
        remote["pricing"]["cents_per_output_token"] = "0.00012300000000001"
        remote["tags"] = []
        self.assertEqual(review("deepinfra", row, remote)[1], ["tools", "output"])

    def test_openrouter_prices_change_after_the_published_cutoff(self):
        cached = {"quantity_unit": "tokens", "meter": "cache_read_tokens", "amount": "0.4", "per": 1000000}
        row = {"capabilities": {}, "limits": {"context_tokens": 1000000, "max_output_tokens": 4096},
               "price_observations": [{"unit": "USD", "max_input_tokens": 272000, "rates": [cached]},
                                      {"unit": "USD", "min_input_tokens": 272001, "rates": [cached]}]}
        live = {"supported_parameters": [], "architecture": {"input_modalities": ["text"]},
                "context_length": 1000000, "top_provider": {"max_completion_tokens": 4096},
                "pricing": {"input_cache_read": "0.0000004", "overrides": [{"min_prompt_tokens": 272000}]}}
        self.assertEqual(review("openrouter", row, live)[1], [])
        row["capabilities"] = {"structured_output": True, "video_input": True}
        self.assertEqual(review("openrouter", row, live)[1], ["structured_output", "video_input"])
        live["supported_parameters"].append("structured_outputs")
        live["architecture"]["input_modalities"].append("video")
        live["pricing"]["overrides"][0]["min_prompt_tokens"] -= 1
        self.assertEqual(review("openrouter", row, live)[1], ["cutoff", "start"])
        live["pricing"]["overrides"][0] = {"min_prompt_tokens": 272000, "input_cache_read": "0"}
        self.assertEqual(review("openrouter", row, live)[1], ["cache_read_tokens"])

    def test_routed_quote_changes_report_missing_and_new_meters_without_losing_other_checks(self):
        rate = {"meter": "cache_read_tokens", "quantity_unit": "tokens", "amount": "0.0012", "per": 1000000}
        row = {"capabilities": {}, "limits": {"context_tokens": 4096, "max_output_tokens": 2048},
               "price_observations": [{"unit": "USD", "rates": [rate]}]}
        live = {"architecture": {"input_modalities": ["text"]}, "supported_parameters": [],
                "context_length": 4096, "top_provider": {"max_completion_tokens": 2048},
                "pricing": {"prompt": "0.00000002"}}
        self.assertEqual(review("openrouter", row, live)[1], ["input_tokens", "cache_read_tokens"])
        row["price_observations"][0]["superseded_by"] = "new"
        row["price_observations"].append({"evidence_ref": "new", "unit": "USD",
                                         "rates": [{**rate, "meter": "input_tokens", "amount": "0.02"}]})
        self.assertEqual(review("openrouter", row, live)[1], [])
        live["pricing"]["input_cache_read"] = "0"
        live["reasoning"] = {"supported_efforts": ["low", "high"]}
        live["supported_parameters"].append("parallel_tool_calls")
        self.assertEqual(review("openrouter", row, live)[1], ["parallel_tools", "efforts", "cache_read_tokens"])

    def test_public_false_and_unreported_media_are_distinct(self):
        row = {"capabilities": {"tools": True, "vision": True, "video_input": False,
                                "structured_output": True, "reasoning": True},
               "limits": {"context_tokens": 4096, "max_output_tokens": 1024},
               "reasoning": {"effortForwarded": True}, "price_observations": []}
        live = {"task": "chat", "capabilities": {"tools": True, "image_input": True, "thinking": True,
                                                 "reasoning_effort": False, "response_format": True},
                "context_length": 4096, "max_output_tokens": 1024, "pricing": {}}
        checks, errors = review("evren", row, live)
        self.assertEqual(errors, ["effort", "tiers"])
        self.assertNotIn("video_input", checks)
        live["capabilities"]["video_input"] = True
        self.assertIn("video_input", review("evren", row, live)[1])
