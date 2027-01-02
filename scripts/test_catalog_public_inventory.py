import json
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from check_public_inventory import SOURCES, capture, detail_issues, endpoint_issues, inventory, listing_changes, review
from compare_catalog import CatalogError


class PublicInventoryTest(unittest.TestCase):
    def test_hosted_nim_directory_holds_missing_public_ids_and_keeps_archived_ids_separate(self):
        rows = [("source", "nvidia", name, "default", {}) for name in ("serving", "removed", "archived")]
        selection = [{"provider": "nvidia", "route": "default", "id": name} for name in ("serving", "removed")]
        with tempfile.TemporaryDirectory() as directory, \
                patch("check_public_inventory.snapshot", return_value={"selection": selection}), \
                patch("check_public_inventory.audit_source", return_value=(rows,)):
            root = Path(directory)
            for provider, (url, field, _) in SOURCES.items():
                items = [{"id": "serving", "object": "model"}] if provider == "nvidia" else []
                (root / sha256(url.encode()).hexdigest()).write_text(json.dumps({field: items} if field else items))
            result = inventory(root, root, include_drafts=True, include_nvidia=True)
            self.assertEqual(result["mismatches"], [["nvidia", "removed", "missing"]])
            self.assertEqual(result["unlistedDrafts"], [["nvidia", "default", "archived"]])
            self.assertEqual(result["checks"], {"nvidia": 3})

    def test_exact_deepinfra_card_checks_chat_access_and_independent_output_limit(self):
        row = {"id": "vendor/name", "limits": {"context_tokens": 4096}}
        listing = {"max_tokens": 4096, "pricing": {}, "tags": ["tools", "featured"]}
        card = {**listing, "model_name": row["id"], "tags": ["tools"], "public": True,
                "type": "text-generation", "max_output_tokens": None,
                "schemas": [{"key": "openai-chat-completions"}]}
        def issues(**changes):
            return detail_issues("deepinfra", row, listing, {**card, **changes})
        self.assertEqual(issues(), [])
        self.assertEqual(issues(model_name="vendor/name-v2"), ["detail_identity"])
        for change in ({"public": 1}, {"deprecated": True}, {"replaced_by": "v2"},
                       {"schemas": []}, {"schemas": None}, {"schemas": [None]}, {"type": "embedding"}):
            with self.subTest(change=change):
                self.assertEqual(issues(**change), ["detail_availability"])
        self.assertEqual(issues(tags=[]), ["detail_tags"])
        self.assertEqual(issues(tags=None), ["detail_tags"])
        self.assertEqual(issues(max_output_tokens=4096), ["detail_output"])
        row["limits"]["max_output_tokens"] = 1024
        self.assertEqual(issues(), ["detail_output"])
        self.assertEqual(issues(max_output_tokens=1024), [])

    def test_archived_sunset_requires_matching_card_date_and_successor(self):
        row = {"id": "lab/v1", "status": "deprecated", "retirement_date": "2027-01-04", "limits": {},
               "request_guidance": {"availability": {"note": "See v2"}},
               "replacement": {"provider": "deepinfra", "model": "lab/v2"}}
        listing = {"model_name": row["id"], "tags": [], "deprecated": 1799055152, "replaced_by": "lab/v2"}
        card = {**listing, "public": True, "type": "text-generation", "max_output_tokens": None,
                "schemas": [{"key": "openai-chat-completions"}]}
        self.assertEqual(detail_issues("deepinfra", row, listing, card), [])
        for change in ({"deprecated": None}, {"deprecated": 1799141552}, {"deprecated": 10**50}, {"private": True},
                       {"replaced_by": "lab/v3"}, {"schemas": []}):
            with self.subTest(change=change):
                self.assertIn("detail_availability", detail_issues("deepinfra", row, listing, {**card, **change}))
        row["retirement_date"] = "2027-01-05"
        self.assertIn("detail_availability", detail_issues("deepinfra", row, listing, card))

    def test_routed_card_cannot_substitute_a_sibling_or_change_parameters(self):
        row = {"id": "lab/model:tee", "capabilities": {}}
        listing = {"supported_parameters": ["tools", "reasoning"], "pricing": {"prompt": "0.1"}}
        card = {**listing, "id": row["id"], "supported_parameters": ["reasoning", "tools"]}
        self.assertEqual(detail_issues("openrouter", row, listing, card), [])
        self.assertEqual(detail_issues("openrouter", row, listing, {**card, "id": "lab/model"}),
                         ["detail_identity"])
        self.assertEqual(detail_issues("openrouter", row, listing,
                                       {**card, "supported_parameters": ["tools"], "pricing": {}}),
                         ["detail_parameters", "detail_pricing"])
        self.assertEqual(endpoint_issues(row, {"id": row["id"], "endpoints": [
            {"status": 0, "model_id": "lab/model"}]}), ["endpoint_identity"])

    def test_missing_routed_parameters_and_lost_chat_access_require_review(self):
        row = {"id": "lab/model"}
        listing = {"supported_parameters": [], "endpoints": ["/api/v1/chat/completions"]}
        card = {**row, **listing}
        self.assertEqual(detail_issues("openrouter", row, listing, card), [])
        for value in (None, [None], {}):
            with self.subTest(value=value):
                self.assertEqual(detail_issues("openrouter", row, listing, {**card, "supported_parameters": value}),
                                 ["detail_parameters"])
        del card["supported_parameters"]
        self.assertEqual(detail_issues("openrouter", row, listing, card), ["detail_parameters"])
        self.assertEqual(detail_issues("openrouter", row, listing, {**row, **listing, "endpoints": [],
                                                                   "expiration_date": "2027-01-01"}),
                         ["detail_expiration_date", "detail_endpoints"])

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

    def test_parallel_call_claim_needs_a_live_endpoint_with_both_parameters(self):
        row = {"id": "vendor/chat", "capabilities": {"tools": True},
               "limits": {"context_tokens": 4096, "max_output_tokens": 2048},
               "price_observations": [{"unit": "USD", "rates": []}],
               "routing": {"activeEndpoints": 1, "parallelToolEndpoints": 0, "toolEndpoints": 1,
                           "implicitEndpoints": 0, "structuredEndpoints": 0, "minContext": 4096, "maxContext": 4096}}
        live = {"architecture": {"input_modalities": ["text"]}, "pricing": {},
                "context_length": 4096, "top_provider": {"max_completion_tokens": 2048},
                "supported_parameters": ["tools", "parallel_tool_calls"]}
        active = {"status": 0, "supported_parameters": ["tools"], "context_length": 4096,
                  "supports_implicit_caching": False}
        endpoints = {"id": row["id"], "endpoints": [
            active, {**active, "status": -2, "supported_parameters": live["supported_parameters"]}]}
        self.assertEqual(review("openrouter", row, live, endpoint_data=endpoints)[1], [])
        self.assertEqual(endpoint_issues(row, endpoints), [])
        row["capabilities"]["parallel_tools"] = True
        self.assertIn("parallel_tools", review("openrouter", row, live, endpoint_data=endpoints)[1])
        active["supported_parameters"].append("parallel_tool_calls")
        self.assertEqual(endpoint_issues(row, endpoints), ["endpoint_coverage"])
        row["routing"]["parallelToolEndpoints"] = 1
        self.assertEqual(endpoint_issues(row, endpoints), [])
        self.assertEqual(review("openrouter", row, live, endpoint_data=endpoints)[1], [])

        self.assertEqual(review("openrouter", row, live)[1], ["missing_endpoints"])
        active["supported_parameters"].remove("parallel_tool_calls")
        self.assertIn("endpoint_coverage", review("openrouter", row, live, endpoint_data=endpoints)[1])

    def test_gateway_parameter_cannot_replace_a_missing_endpoint_count(self):
        row = {"id": "vendor/chat", "capabilities": {"tools": True, "parallel_tools": True},
               "limits": {"context_tokens": 4096, "max_output_tokens": 2048},
               "price_observations": [{"unit": "USD", "rates": []}]}
        live = {"architecture": {"input_modalities": ["text"]}, "pricing": {},
                "context_length": 4096, "top_provider": {"max_completion_tokens": 2048},
                "supported_parameters": ["tools", "parallel_tool_calls"]}
        endpoints = {"id": row["id"], "endpoints": [{"status": 0, "context_length": 4096,
                     "supports_implicit_caching": False, "supported_parameters": live["supported_parameters"]}]}
        for data in [{}, {"routing": {}}, *({"routing": {"parallelToolEndpoints": n}}
                                            for n in (None, True, -1, "1"))]:
            with self.subTest(data=data):
                issues = review("openrouter", {**row, **data}, live, endpoint_data=endpoints)[1]
                self.assertIn("parallel_tools", issues)
                self.assertIn("endpoint_coverage", issues)

    def test_weekday_headline_can_match_either_complete_window(self):
        weekdays = ["monday", "tuesday", "wednesday", "thursday", "friday"]
        windows = [{"utc_days": ["saturday", "sunday"], "prompt": "0.000001", "completion": "0.000004"}]
        for start, end, factor in [(0, 100, 1), (100, 400, 2), (400, 600, 1), (600, 1000, 2), (1000, 0, 1)]:
            windows.append({"utc_days": weekdays, "utc_start": start, "utc_end": end,
                            "prompt": f"0.00000{factor}", "completion": f"0.00000{4 * factor}"})
        prices = {"prompt": "0.000002", "completion": "0.000008", "overrides": windows}
        live = {"architecture": {"input_modalities": ["text"]}, "supported_parameters": [],
                "context_length": 4096, "top_provider": {"max_completion_tokens": 2048}, "pricing": prices}
        row = {"capabilities": {}, "limits": {"context_tokens": 4096, "max_output_tokens": 2048},
               "price_observations": [
                   {"scope": scope, "unit": "USD", "rates": [
                       {"meter": meter, "quantity_unit": "tokens", "amount": str(rate), "per": 1000000}
                       for meter, rate in [("input_tokens", factor), ("output_tokens", 4 * factor)]]}
                   for scope, factor in [("Off peak including weekends", 1), ("Weekdays 01–04 and 06–10 UTC", 2)]]}
        self.assertEqual(review("openrouter", row, live)[1], [])
        prices["prompt"] = "0.000001"
        self.assertEqual(review("openrouter", row, live)[1], ["weekly_headline"])
        prices["completion"] = "0.000004"
        self.assertEqual(review("openrouter", row, live)[1], [])
        windows[4]["prompt"] = "0.000001"
        self.assertEqual(review("openrouter", row, live)[1], ["input_tokens"])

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
        live["pricing"]["prompt"] = "0.000002"
        self.assertEqual(review("openrouter", row, live)[1], [])
        live["pricing"]["prompt"] = "0"
        self.assertEqual(review("openrouter", row, live)[1], ["daily_headline"])
        live["pricing"]["prompt"] = "0.000001"
        windows[1].update(utc_start=200, prompt="0.000003", min_prompt_tokens=5)
        self.assertEqual(review("openrouter", row, live)[1], ["windows", "cutoff", "input_tokens"])
        windows.pop()
        self.assertEqual(review("openrouter", row, live)[1], ["windows"])

    def test_daily_headline_cannot_mix_two_valid_windows(self):
        row = {"capabilities": {}, "limits": {"context_tokens": 4096, "max_output_tokens": 2048},
               "price_observations": [
                   {"scope": scope, "unit": "USD", "rates": [
                       {"meter": meter, "quantity_unit": "tokens", "per": 1000000, "amount": amount}
                       for meter, amount in (("input_tokens", prompt), ("output_tokens", completion))]}
                   for scope, prompt, completion in [("Daily 15:00–01:00 UTC", "1", "3"),
                                                     ("Daily 01:00–15:00 UTC", "2", "6")]]}
        live = {"architecture": {"input_modalities": ["text"]}, "supported_parameters": [],
                "context_length": 4096, "top_provider": {"max_completion_tokens": 2048},
                "pricing": {"prompt": "0.000001", "completion": "0.000006", "overrides": [
                    {"utc_start": 1500, "utc_end": 100, "prompt": "0.000001", "completion": "0.000003"},
                    {"utc_start": 100, "utc_end": 1500, "prompt": "0.000002", "completion": "0.000006"}]}}
        self.assertEqual(review("openrouter", row, live)[1], ["daily_headline"])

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

    def test_deepinfra_rechecks_discounts_and_service_tiers_including_cache(self):
        def quote(scope, amount):
            return {"scope": scope, "unit": "USD", "rates": [
                {"meter": side + "_tokens", "quantity_unit": "tokens", "amount": amount, "per": 1000000}
                for side in ("input", "output", "cache_read")]}

        quotes = [quote("Standard", "1"), quote("promotional Standard", "0.95"),
                  quote("promotional Flex", "0.95"), quote("promotional Priority", "1.425")]
        row = {"capabilities": {}, "limits": {"context_tokens": 4096}, "price_observations": quotes}
        pricing = {"cents_per_input_token": "0.0001", "cents_per_output_token": "0.0001",
                   "rate_per_input_token_cached": "1", "discount": "0.05",
                   "rate_per_service_tier_flex": "1", "rate_per_service_tier_priority": "1.5"}
        live = {"tags": [], "max_tokens": 4096, "pricing": pricing}
        self.assertEqual(review("deepinfra", row, live)[1], [])
        quotes[2]["rates"][-1]["amount"] = "0.76"
        self.assertEqual(review("deepinfra", row, live)[1], ["flex_rates"])
        quotes[2]["superseded_by"] = "replacement"
        self.assertIn("missing_flex", review("deepinfra", row, live)[1])
        quotes.append(quote("promotional Flex", "0.95"))
        self.assertEqual(review("deepinfra", row, live)[1], [])
        pricing["discount"] = None
        self.assertIn("flex_promotion", review("deepinfra", row, live)[1])
        self.assertIn("unexpected_tier", review("deepinfra", row, live)[1])

    def test_routed_image_and_long_cache_rates_do_not_replace_default_meters(self):
        rates = [{"quantity_unit": "tokens", "per": 1000000, "meter": meter,
                  "amount": amount, "condition": condition}
                 for meter, amount, condition in [
                     ("input_tokens", "0.05", "Text tokens"), ("input_tokens", "0.1", "Image tokens"),
                     ("cache_write_tokens", "5", "5-minute retention"),
                     ("cache_write_tokens", "8", "1-hour retention")]]
        row = {"capabilities": {}, "limits": {"context_tokens": 4096, "max_output_tokens": 256},
               "price_observations": [{"unit": "USD", "rates": rates}]}
        live = {"supported_parameters": [], "architecture": {"input_modalities": ["text"]},
                "context_length": 4096, "top_provider": {"max_completion_tokens": 256},
                "pricing": {"prompt": "0.00000005", "image_token": "0.0000001",
                            "input_cache_write": "0.000005", "input_cache_write_1h": "0.000008"}}
        self.assertEqual(review("openrouter", row, live)[1], [])
        rates.reverse()
        live["pricing"]["image_token"] = "0.00000015"
        del live["pricing"]["input_cache_write_1h"]
        self.assertEqual(review("openrouter", row, live)[1], ["cache_write_tokens_1h", "image_tokens"])
        rates.append(rates[0])
        with self.assertRaisesRegex(ValueError, "Ambiguous inventory meter"):
            review("openrouter", row, live)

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
        self.assertEqual(review("openrouter", row, live)[1],
                         ["parallel_tools", "missing_endpoints", "efforts", "cache_read_tokens"])

    def test_public_false_and_unreported_media_are_distinct(self):
        row = {"capabilities": {"tools": True, "vision": True, "video_input": False,
                                "structured_output": True, "reasoning": True},
               "limits": {"context_tokens": 4096, "max_output_tokens": 1024},
               "reasoning": {"effortForwarded": True}, "price_observations": []}
        live = {"task": "chat", "is_online": True, "capabilities": {"tools": True, "image_input": True, "thinking": True,
                                                 "reasoning_effort": False, "response_format": True},
                "context_length": 4096, "max_output_tokens": 1024, "pricing": {}}
        checks, errors = review("evren", row, live)
        self.assertEqual(errors, ["effort", "tiers"])
        self.assertNotIn("video_input", checks)
        for value in (False, None, 1):
            self.assertIn("online", review("evren", row, {**live, "is_online": value})[1])
        del row["capabilities"]["video_input"]
        self.assertNotIn("video_input", review("evren", row, live)[0])
        row["capabilities"]["video_input"] = True
        self.assertIn("video_input", review("evren", row, live)[1])
        row["capabilities"]["video_input"] = False
        live["capabilities"]["video_input"] = True
        self.assertIn("video_input", review("evren", row, live)[1])
