from hashlib import sha256
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from catalog_prices import CatalogError, serving_profile_sha256, tool_calling_status, validate_model_metadata
from normalize_catalog import model_for_wire, normalize, normalize_prices


class NormalizeCatalogTest(unittest.TestCase):
    def test_billing_terms_and_request_advice_never_set_wire_fields(self):
        doc = {"provider": "nvidia", "appliesTo": "abc", "metadataRoutes": ["default"],
               "method": "published_documentation", "sourceSha256": "d" * 64}
        note = {"note": "Omit the cache switch.", "evidence_ref": "doc"}
        row = {"capabilities": {"status": "unverified"}, "cache": {"mode": "unverified"},
               "reasoning": {"status": "unverified"}, "request_guidance": {"cacheMode": note},
               "billing_basis": {"kind": "developer_access", "evidence_ref": "doc"}}
        evidence = {"doc": doc}
        validate_model_metadata(row, evidence, "nvidia", "abc", "default", "source")
        self.assertEqual(model_for_wire(row, evidence), {})
        annotated = {**row, "billing_basis": {**row["billing_basis"], "note": "Model-specific terms apply."}}
        validate_model_metadata(annotated, evidence, "nvidia", "abc", "default", "source")
        self.assertEqual(model_for_wire(annotated, evidence), {})
        with self.assertRaisesRegex(CatalogError, "exact model evidence"):
            validate_model_metadata(annotated, {"doc": {**doc, "appliesTo": "nvidia"}},
                                    "nvidia", "abc", "default", "source")
        for invalid in ({"billing_basis": {"kind": "plan_credits", "evidence_ref": "doc"}},
                        {"billing_basis": {**row["billing_basis"], "note": ""}},
                        {"billing_basis": {**row["billing_basis"], "usage_evidence_ref": "doc"}},
                        {"price_observations": [{"unit": "USD"}]},
                        {"request_guidance": {"streaming": note}},
                        {"request_guidance": {"outputBudget": note}},
                        {"request_guidance": {"cacheMode": {**note, "note": ""}}},
                        {"request_guidance": {"cacheMode": {**note, "evidence_ref": "missing"}}},
                        {"cache": {"mode": "unsupported", "evidence_ref": "doc"}}):
            with self.subTest(fields=invalid), self.assertRaises(CatalogError):
                validate_model_metadata({**row, **invalid}, evidence, "nvidia", "abc", "default", "source")

    def test_streaming_constraint_requires_both_capabilities_and_exact_documentation(self):
        doc = {"provider": "lab", "appliesTo": "abc", "metadataRoutes": ["default"],
               "method": "published_documentation", "sourceSha256": "a" * 64}
        caps = {"status": "documented", "evidence_ref": "doc", "structured_output": True, "streaming": True}
        row = {"capabilities": caps, "reasoning": {"status": "unverified"}, "cache": {"mode": "unverified"}}
        note = {"note": "Use JSON Schema with streaming disabled.", "evidence_ref": "card"}
        annotated = {**row, "request_guidance": {"structuredOutput": note}}
        evidence = {"doc": doc, "card": doc}
        validate_model_metadata(annotated, evidence, "lab", "abc", "default", "source")
        self.assertEqual(model_for_wire(annotated, evidence), model_for_wire(row, evidence))
        for flag in ("structured_output", "streaming"):
            with self.subTest(flag=flag), self.assertRaises(CatalogError):
                validate_model_metadata({**annotated, "capabilities": {**caps, flag: False}},
                                        evidence, "lab", "abc", "default", "source")
        for invalid in ({"appliesTo": "lab"}, {"method": "provider_api"}, {"sourceSha256": ""},
                        {"metadataRoutes": ["default", "responses"]}):
            with self.subTest(fields=invalid), self.assertRaises(CatalogError):
                validate_model_metadata(annotated, {**evidence, "card": {**doc, **invalid}},
                                        "lab", "abc", "default", "source")

    def test_retirement_date_never_assumes_a_cutoff_instant(self):
        doc = {"provider": "lab", "appliesTo": "abc", "metadataRoutes": ["default"],
               "method": "published_documentation"}
        row = {"status": "deprecated", "lifecycle_evidence_ref": "doc", "retirement_date": "2027-03-30",
               "capabilities": {"status": "unverified"}, "cache": {"mode": "unverified"},
               "reasoning": {"status": "unverified"}}
        validate_model_metadata(row, {"doc": doc}, "lab", "abc", "default", "source")
        self.assertEqual(model_for_wire(row, {"doc": doc}), {"status": "deprecated"})
        for invalid in ({"status": "active"}, {"retirement_date": "2027-02-30"},
                        {"retires_at": "2027-03-30T00:00:00Z"}):
            with self.subTest(change=invalid), self.assertRaises(CatalogError):
                validate_model_metadata({**row, **invalid}, {"doc": doc}, "lab", "abc", "default", "source")

    def test_per_feature_evidence_and_conditional_limits(self):
        doc = {"provider": "lab", "appliesTo": "abc", "metadataRoutes": ["default"],
               "method": "published_documentation"}
        evidence = {"doc": doc, "media": doc, "other": {**doc, "metadataRoutes": ["chat"]}}
        row = {"capabilities": {"status": "documented", "reasoning": True, "evidence_ref": "doc",
                                "vision": False, "feature_sources": {"vision": "media"}},
               "reasoning_evidence_ref": "doc", "cache": {"mode": "unverified"},
               "reasoning": {"status": "documented", "toggle": True, "effortValues": ["high", "low"],
                             "budgetTokens": {"min": 1}, "effortBudgetExclusive": True},
               "limits": {"context_tokens": 1024, "output_evidence_ref": "doc",
                          "output_by_thinking": {"enabled": 500, "disabled": 200}}}
        def check(candidate):
            validate_model_metadata(candidate, evidence, "lab", "abc", "default", "source")

        check(row)
        check({**row, "reasoning": {**row["reasoning"], "effort_evidence_ref": "media"}})
        with self.assertRaises(CatalogError):
            check({**row, "reasoning": {**row["reasoning"], "effort_evidence_ref": "other"}})
        wire = model_for_wire(row, evidence)
        self.assertEqual(wire["limits"], {"context_tokens": 1024})
        self.assertEqual(wire["reasoning"], {"toggle": True, "effortValues": ["high", "low"]})
        self.assertEqual(wire["capabilities"], {"reasoning": True, "vision": False})
        labels = {"output_labels_by_thinking": {"enabled": "256K", "disabled": "128K"},
                  "output_evidence_ref": "doc"}
        check({**row, "limits": labels})
        self.assertNotIn("limits", model_for_wire({**row, "limits": labels}, evidence))
        for invalid in ({"output_labels_by_thinking": {"enabled": "256K"}},
                        {"output_labels_by_thinking": {"enabled": "256", "disabled": "128K"}},
                        {"output_evidence_ref": "other"}, {"output_by_thinking": {"enabled": 500, "disabled": 200}},
                        {"max_output_tokens": 128}, {"output_label": "128K"}, {"output_bound": "remaining_context"}):
            with self.subTest(fields=invalid), self.assertRaises(CatalogError):
                check({**row, "limits": {**labels, **invalid}})
        shared = {"context_tokens": 1024, "output_bound": "remaining_context", "output_evidence_ref": "doc",
                  "default_output_tokens": 256}
        check({**row, "limits": shared})
        self.assertEqual(model_for_wire({**row, "limits": shared}, evidence)["limits"], {"context_tokens": 1024})
        approximate = {"context_label": "1040K", "output_bound": "remaining_context", "output_evidence_ref": "doc"}
        check({**row, "limits": approximate})
        self.assertNotIn("limits", model_for_wire({**row, "limits": approximate}, evidence))
        for invalid in ("", "0K", "unknown", "1040"):
            with self.subTest(label=invalid), self.assertRaises(CatalogError):
                check({**row, "limits": {**approximate, "context_label": invalid}})
        visible = {"context_tokens": 1024, "default_visible_output_tokens": 256, "output_evidence_ref": "doc"}
        check({**row, "limits": visible})
        self.assertEqual(model_for_wire({**row, "limits": visible}, evidence)["limits"], {"context_tokens": 1024})
        for invalid in ({"max_output_tokens": 512}, {"output_bound": "remaining_context"},
                        {"output_evidence_ref": "other"}, {"default_visible_output_tokens": False},
                        {"default_visible_output_tokens": 1025}, {"default_visible_output_tokens": 0}):
            with self.subTest(fields=invalid), self.assertRaises(CatalogError):
                check({**row, "limits": {**visible, **invalid}})
        for invalid in (False, True, 0, -10, 1025, "256"):
            with self.subTest(default=invalid), self.assertRaises(CatalogError):
                check({**row, "limits": {**shared, "default_output_tokens": invalid}})
        with self.assertRaises(CatalogError):
            check({**row, "limits": {**row["limits"], "default_output_tokens": 256}})
        for table, fields in [
                ("capabilities", {"feature_sources": {"audio_input": "doc"}}),
                ("capabilities", {"feature_sources": {"vision": "other"}}),
                ("capabilities", {"parallel_tools": True}),
                ("capabilities", {"feature_sources": {"reasoning": "doc"}}),
                ("limits", {"output_by_thinking": {"enabled": 5}}),
                ("limits", {"output_evidence_ref": "other"}),
                ("limits", {"max_output_tokens": 100}),
                ("limits", {"output_bound": "remaining_context"})]:
            with self.subTest(fields=fields), self.assertRaises(CatalogError):
                check({**row, table: {**row[table], **fields}})
        for field in ("toggle", "budgetTokens", "effortValues"):
            with self.subTest(field=field), self.assertRaises(CatalogError):
                check({**row, "reasoning": {k: v for k, v in row["reasoning"].items() if k != field}})
        row["limits"] = {"output_bound": "remaining_context", "output_evidence_ref": "doc"}
        with self.assertRaises(CatalogError):
            check(row)
        row["limits"]["context_tokens"] = 1024
        check(row)
        self.assertEqual(model_for_wire(row, evidence)["limits"], {"context_tokens": 1024})

    def test_larger_provider_output_bound_retains_the_lower_reviewed_setup_limit(self):
        doc = {"provider": "lab", "appliesTo": "abc", "metadataRoutes": ["default"], "method": "provider_api"}
        evidence = {"new": doc, "old": doc, "other": {**doc, "appliesTo": "lab"}}
        bounds = {"max_output_tokens": 900, "setup_max_output_tokens": 400,
                  "setup_output_evidence_ref": "old", "output_evidence_ref": "new"}
        model = {"limits": bounds, "capabilities": {"status": "unverified"},
                 "reasoning": {"status": "unverified"}, "cache": {"mode": "unverified"}}
        def check(values):
            validate_model_metadata({**model, "limits": values}, evidence, "lab", "abc", "default", "source")

        check(bounds)
        self.assertEqual(model_for_wire(model, evidence)["limits"], {"max_output_tokens": 400})
        for key in bounds:
            with self.subTest(omitted=key), self.assertRaises(CatalogError):
                check({k: v for k, v in bounds.items() if k != key})
        for value in (0, True, 900, 901):
            with self.subTest(cap=value), self.assertRaises(CatalogError):
                check({**bounds, "setup_max_output_tokens": value})
        for ref in ("other", "new"):
            with self.subTest(ref=ref), self.assertRaises(CatalogError):
                check({**bounds, "setup_output_evidence_ref": ref})

    def test_reasoning_defaults_numeric_effort_and_cache_lifetimes_stay_editorial(self):
        evidence = {"doc": {"provider": "lab", "appliesTo": "abc", "metadataRoutes": ["default"],
                            "method": "published_documentation"}}
        row = {"capabilities": {"status": "documented", "evidence_ref": "doc",
                                "reasoning": True, "prompt_cache": True},
               "reasoning_evidence_ref": "doc",
               "reasoning": {"status": "documented", "effortValues": ["low", "high"],
                             "mandatory": True, "defaultEffort": "high", "defaultEnabled": True,
                             "effortRange": {"min": 1, "max": 100}},
               "cache": {"mode": "automatic_and_explicit", "evidence_ref": "doc", "minPromptTokens": 1024,
                         "explicitTtlSeconds": [1800, 43200], "defaultExplicitTtlSeconds": 1800}}
        validate_model_metadata(row, evidence, "lab", "abc", "default", "source")
        wire = model_for_wire(row, evidence)
        self.assertEqual(wire["reasoning"], {"effortValues": ["low", "high"]})
        self.assertNotIn("cache", wire)
        automatic = {"mode": "automatic", "evidence_ref": "doc", "automaticTtlSeconds": [300, 3600],
                     "defaultAutomaticTtlSeconds": 300}
        validate_model_metadata({**row, "cache": automatic}, evidence, "lab", "abc", "default", "source")
        self.assertEqual(model_for_wire({**row, "cache": automatic}, evidence), wire)
        for invalid in ({"automaticTtlSeconds": [300, 300]}, {"defaultAutomaticTtlSeconds": 900},
                        {"mode": "automatic_and_explicit"}, {"explicitTtlSeconds": [300]},
                        {"defaultExplicitTtlSeconds": 300}, {"automaticTtlSeconds": [True, 300]}):
            with self.subTest(fields=invalid), self.assertRaises(CatalogError):
                validate_model_metadata({**row, "cache": {**automatic, **invalid}}, evidence, "lab", "abc",
                                        "default", "source")
        minimum = {"mode": "explicit", "evidence_ref": "doc", "minExplicitTtlSeconds": 1800}
        validate_model_metadata({**row, "cache": minimum}, evidence, "lab", "abc", "default", "source")
        self.assertEqual(model_for_wire({**row, "cache": minimum}, evidence), wire)
        for invalid in ({"minExplicitTtlSeconds": 0}, {"minExplicitTtlSeconds": True}, {"mode": "automatic"},
                        {"explicitTtlSeconds": [1800], "defaultExplicitTtlSeconds": 1800}):
            with self.subTest(fields=invalid), self.assertRaises(CatalogError):
                validate_model_metadata({**row, "cache": {**minimum, **invalid}}, evidence, "lab", "abc",
                                        "default", "source")
        prefix = {**row, "cache": {"mode": "prefix_matching", "evidence_ref": "doc"}}
        validate_model_metadata(prefix, evidence, "lab", "abc", "default", "source")
        self.assertNotIn("prompt_cache", model_for_wire(prefix, evidence)["capabilities"])
        example = {**prefix, "cache": {**prefix["cache"], "implicit_example_ref": "example"}}
        source = {**evidence["doc"], "sourceSha256": "a" * 64}
        validate_model_metadata(example, {**evidence, "example": source}, "lab", "abc", "default", "source")
        self.assertEqual(model_for_wire(example, evidence), model_for_wire(prefix, evidence))
        for invalid in ({"appliesTo": "lab"}, {"metadataRoutes": ["default", "other"]},
                        {"sourceSha256": ""}, {"method": "provider_api"}):
            with self.subTest(fields=invalid), self.assertRaises(CatalogError):
                validate_model_metadata(example, {**evidence, "example": {**source, **invalid}},
                                        "lab", "abc", "default", "source")
        for section, invalid in {
                "reasoning": [{"defaultEffort": "unknown"}, {"mandatory": 1}, {"toggle": True},
                              {"defaultEnabled": False}, {"effortValues": ["high", "none"]},
                              {"effortRange": {"min": True, "max": 100}}, {"effortRange": {"min": 3, "max": 2}},
                              {"defaultBudgetTokens": 20}, {"budgetTokens": {"min": 1, "max": 8}, "defaultBudgetTokens": 9}],
                "cache": [{"minPromptTokens": 0}, {"mode": "automatic"}, {"mode": "prefix_matching"},
                          {"explicitTtlSeconds": [1800, 1800]},
                          {"defaultExplicitTtlSeconds": 300}, {"explicitTtlSeconds": [1800, False]}],
        }.items():
            for change in invalid:
                with self.subTest(change=change), self.assertRaises(CatalogError):
                    validate_model_metadata({**row, section: {**row[section], **change}}, evidence,
                                            "lab", "abc", "default", "source")

    def test_endpoint_cache_observation_cannot_become_a_runtime_flag(self):
        evidence = {"model": {"provider": "lab", "appliesTo": "abc", "metadataRoutes": ["default"],
                              "method": "provider_api", "sourceSha256": "1" * 64}}
        row = {"capabilities": {"status": "advertised", "evidence_ref": "model", "prompt_cache": True},
               "reasoning": {"status": "unverified"},
               "cache": {"mode": "automatic", "status": "advertised", "evidence_ref": "model"},
               "limits": {"output_label": "32K"}}
        validate_model_metadata(row, evidence, "lab", "abc", "default", "source")
        self.assertEqual(model_for_wire(row, evidence), {})
        mixed = {**row["cache"], "mode": "endpoint_dependent", "implicitEndpoints": 1, "activeEndpoints": 3}
        partial = {**row, "cache": mixed,
                   "capabilities": {"status": "advertised", "evidence_ref": "model", "streaming": False}}
        validate_model_metadata(partial, evidence, "lab", "abc", "default", "source")
        self.assertEqual(model_for_wire(partial, evidence), {"capabilities": {"streaming": False}})
        with self.assertRaises(CatalogError):
            validate_model_metadata({**row, "cache": mixed}, evidence, "lab", "abc", "default", "source")
        for change in ({"implicitEndpoints": 0}, {"activeEndpoints": 1}, {"implicitEndpoints": True},
                       {"implicitEndpoints": 4}, {"mode": "automatic"}, {"activeEndpoints": None}):
            with self.subTest(change=change), self.assertRaises(CatalogError):
                validate_model_metadata({**partial, "cache": {**mixed, **change}}, evidence,
                                        "lab", "abc", "default", "source")
        for change in ({"appliesTo": "lab"}, {"sourceSha256": None}, {"metadataRoutes": ["default", "alt"]}):
            with self.assertRaises(CatalogError):
                validate_model_metadata(row, {"model": {**evidence["model"], **change}}, "lab", "abc", "default", "source")
        for mode in ("explicit", "unsupported", "unverified"):
            with self.assertRaises(CatalogError):
                validate_model_metadata({**row, "cache": {**row["cache"], "mode": mode}},
                                        evidence, "lab", "abc", "default", "source")

    def test_endpoint_coverage_needs_the_exact_feed_and_stays_out_of_the_wire(self):
        evidence = {"ref": {"provider": "openrouter", "appliesTo": "a/b", "metadataRoutes": ["default"],
                            "method": "provider_api", "sourceSha256": "a" * 64,
                            "sourceUrl": "https://openrouter.ai/api/v1/models/a/b/endpoints"}}
        report = {"activeEndpoints": 2, "toolEndpoints": 1, "parallelToolEndpoints": 1,
                  "structuredEndpoints": 0, "implicitEndpoints": 0, "evidence_ref": "ref",
                  "minContext": 1024, "maxContext": 2048}
        row = {"capabilities": {"status": "advertised", "tools": True, "tools_status": "advertised",
                                "parallel_tools": True, "evidence_ref": "ref"},
               "reasoning": {"status": "unverified"}, "cache": {"mode": "unverified"},
               "limits": {"context_tokens": 2048}, "routing": report}
        def check(candidate):
            validate_model_metadata(candidate, evidence, "openrouter", "a/b", "default", "source")
        check(row)
        self.assertEqual(model_for_wire(row, evidence), {"limits": {"context_tokens": 2048}})
        for bad in ({"activeEndpoints": True}, {"implicitEndpoints": -1}, {"implicitEndpoints": 3},
                    {"parallelToolEndpoints": 2}, {"parallelToolEndpoints": 0}, {"minContext": 2049},
                    {"maxContext": 4096}, {"structuredEndpoints": 1}, {"unexpected": 0}):
            with self.subTest(change=bad), self.assertRaises(CatalogError):
                check({**row, "routing": {**report, **bad}})
        evidence["ref"]["sourceUrl"] = "https://openrouter.ai/api/v1/models/a/b:free/endpoints"
        with self.assertRaises(CatalogError):
            check(row)

    def test_negative_inventory_declarations_survive_normalization(self):
        model = {"capabilities": {"status": "advertised", "streaming": False, "tools": False},
                 "reasoning": {"status": "unverified"}}
        self.assertEqual(model_for_wire(model, {})["capabilities"], {"streaming": False, "tools": False})

    def test_keeps_every_curated_deployment_and_qualifies_only_representable_rates(self):
        source = Path(__file__).resolve().parents[1] / "curation"
        bundle, report = normalize(source, "staging", 1, 1)
        self.assertEqual(bundle, normalize(source, "staging", 1, 1)[0])
        evren = next(provider for provider in bundle["providers"] if provider["id"] == "evren")
        self.assertTrue(evren["models"])
        streamable = {model["id"]: model.get("capabilities") for model in evren["models"]
                      if model.get("capabilities", {}).get("streaming")}
        self.assertEqual(streamable, {
            "deepseek-v4.1-flash": {"streaming": True, "tools": True},
            "gemma-4-31b": {"streaming": True, "tools": True},
            "glm-5.3": {"streaming": True},
            "qwen3-vl-30b": {"streaming": True, "tools": True},
            "qwen3.8-flash-next": {"streaming": True, "tools": True},
        })
        overrides = {row["model"]: row["compat"] for row in evren["model_overrides"]}
        self.assertEqual(overrides, {model: {
            "stream_usage": "include_usage",
            "usage_layout": "evren",
            "error_profile": "evren",
        } for model in streamable})
        self.assertTrue(any(row["provider"] == "openai" for row in bundle["prices"]))
        self.assertFalse(any(row["provider"] == "evren" for row in bundle["prices"]))
        qualified = {(provider["id"], row.get("route", "default"), row["id"])
                     for provider in bundle["providers"] for row in provider["models"]
                     if row.get("capabilities", {}).get("streaming") is True}
        self.assertEqual(qualified, {("evren", "default", model) for model in streamable})
        evidence = {row["id"]: row for row in bundle["evidence"]}
        self.assertEqual(
            {ref: (row["appliesTo"], row["method"]) for ref, row in evidence.items()
             if ref.startswith("tool-round-trip-")},
            {"tool-round-trip-" + sha256(deployment.encode()).hexdigest(): (deployment, "contract")
             for deployment in ("evren/default/deepseek-v4.1-flash", "evren/default/gemma-4-31b",
                                "evren/default/qwen3-vl-30b", "evren/default/qwen3.8-flash-next")},
        )
        priced = set()
        for rate in bundle["prices"]:
            ref = "/".join((rate["provider"], rate["route"], rate["model"]))
            self.assertEqual(evidence[rate["evidenceRef"]]["appliesTo"], ref)
            priced.add(ref)
        held = {row["deployment"] for row in report["priceHeld"]}
        declared = {"/".join((provider["id"], model.get("route", "default"), model["id"]))
                    for provider in bundle["providers"] for model in provider["models"]}
        self.assertFalse(priced & held)
        self.assertEqual(priced | held, declared)
        inventory = report["deploymentInventory"]
        self.assertEqual(len(inventory), len(declared))
        for row in inventory:
            self.assertEqual(row["capabilities"]["tools_status"], row["toolCallingStatus"])
        self.assertEqual(sum(sum(group.values()) for group in report["toolCallingCoverage"].values()), len(declared))
        self.assertEqual(report["toolCallingCoverage"]["evren"], {"advertised": 2, "verified": 4})
        self.assertEqual({"/".join((row["provider"], row["route"], row["model"])) for row in inventory}, declared)
        self.assertEqual({(row["provider"], row["route"], row["model"]) for row in inventory
                          if row["textStreamQualification"] == "conformance_recorded"}, qualified)

    def test_keeps_exact_route_reasoning_values_with_separate_source_evidence(self):
        source = Path(__file__).resolve().parents[1] / "curation"
        bundle, report = normalize(source, "staging", 1, 1)
        providers = {row["id"]: row for row in bundle["providers"]}
        models = {row["id"]: row for row in providers["openai"]["models"]}
        model = models["gpt-5.5"]
        self.assertEqual(model["reasoning"]["effortValues"], ["none", "low", "medium", "high", "xhigh"])
        self.assertNotIn("reasoning_evidence_ref", model)
        self.assertNotIn("none", models["gpt-6.2-sol"]["reasoning"]["effortValues"])
        bedrock = {row["id"]: row for row in providers["amazon-bedrock"]["models"]}
        self.assertEqual(bedrock["us.zai.glm-5.3"]["reasoning"]["effortValues"], ["low", "medium", "high", "xhigh", "max"])
        self.assertEqual(bedrock["us.zai.glm-5.4"]["reasoning"]["effortValues"], ["low", "high", "max"])
        self.assertFalse(any("reasoning" in row for row in providers["evren"]["models"]))
        self.assertFalse(any("reasoning" in row for row in providers["openrouter"]["models"]))
        claude = {row["id"]: row["reasoning"] for row in providers["anthropic"]["models"]}
        self.assertTrue(claude["claude-sonnet-5"]["toggle"])
        for mid in ("claude-opus-5", "claude-haiku-5-5"):
            self.assertEqual(claude[mid], {"effortValues": ["low", "medium", "high", "xhigh", "max"]})
        for provider in providers.values():
            for row in provider["models"]:
                self.assertNotIn("cache", row)
                self.assertNotIn("status", row.get("capabilities", {}))
                self.assertNotIn("tools_status", row.get("capabilities", {}))
                self.assertNotIn("tools_source_ref", row.get("capabilities", {}))
                self.assertNotIn("status", row.get("reasoning", {}))
                self.assertNotIn("effortAliases", row.get("reasoning", {}))
                self.assertLessEqual(set(row.get("reasoning", {})), {"effortValues", "toggle", "budgetTokens"})
        evidence = {row["id"]: row for row in bundle["evidence"]}
        deployment = "openai/responses/gpt-5.5"
        ref = report["reasoningEvidenceRefs"][deployment]
        self.assertEqual(evidence[ref]["appliesTo"], deployment)
        self.assertEqual(report["sourceEvidenceRefs"][ref], "openai-gpt-5.5-model")
        gemini_ref = report["reasoningEvidenceRefs"]["gemini/default/gemini-4-neon"]
        self.assertNotIn("reviewUrl", evidence[gemini_ref])
        self.assertNotIn("metadataRoutes", evidence[gemini_ref])
        gateway = "openrouter/default/openai/gpt-6.2-sol"
        self.assertNotIn(gateway, report["reasoningEvidenceRefs"])
        self.assertIn("reasoning", report["metadataEvidenceRefs"][gateway])
        self.assertNotIn("?", evidence[gemini_ref]["sourceUrl"])


    def test_rejects_inventory_promotion_and_cross_route_metadata(self):
        model = {
            "capabilities": {"status": "documented", "reasoning": True},
            "reasoning": {"status": "documented", "effortValues": ["low"]},
            "reasoning_evidence_ref": "source",
            "cache": {"mode": "unverified"},
        }
        evidence = {
            "source": {"provider": "example-ai", "appliesTo": "Example/Model",
                       "metadataRoutes": ["default"], "method": "published_documentation"},
        }
        with self.assertRaisesRegex(CatalogError, "serving route and model"):
            validate_model_metadata(model, evidence, "example-ai", "Example/Model", "responses", "fixture")
        evidence["source"]["method"] = "provider_api"
        with self.assertRaisesRegex(CatalogError, "serving API contract"):
            validate_model_metadata(model, evidence, "example-ai", "Example/Model", "default", "fixture")
        evidence["source"]["method"] = "published_documentation"
        model["capabilities"]["status"] = "advertised"
        with self.assertRaisesRegex(CatalogError, "documented capability"):
            validate_model_metadata(model, evidence, "example-ai", "Example/Model", "default", "fixture")

    def test_stream_qualification_is_independent_of_documentation_and_route(self):
        provider = {"id": "example-ai", "protocol": "openai-chat",
                    "base_url": "https://api.example.ai/v1", "auth": {"mode": "bearer"}}
        model = {
            "id": "Example/Model", "kind": "chat",
            "capabilities": {"status": "documented", "streaming": True, "tools": True,
                             "evidence_ref": "docs"},
            "reasoning": {"status": "unverified"}, "cache": {"mode": "unverified"},
        }
        evidence = {"docs": {"provider": "example-ai", "appliesTo": "Example/Model",
                             "metadataRoutes": ["default", "alt"], "method": "published_documentation"},
                    "stream": {"provider": "example-ai", "appliesTo": "Example/Model",
                               "metadataRoutes": ["default"], "method": "contract"}}
        validate_model_metadata(model, evidence, "example-ai", "Example/Model", "default", "fixture")
        self.assertEqual(model_for_wire(model, evidence)["capabilities"], {"tools": True})
        model["capabilities"]["streaming_evidence_ref"] = "docs"
        with self.assertRaisesRegex(CatalogError, "exact model and route conformance evidence"):
            validate_model_metadata(model, evidence, "example-ai", "Example/Model", "default", "fixture")
        model["capabilities"]["streaming_evidence_ref"] = "stream"
        with self.assertRaisesRegex(CatalogError, "exact model and route conformance evidence"):
            validate_model_metadata(model, evidence, "example-ai", "Example/Model", "default", "fixture")
        evidence["stream"]["streamingConformance"] = {"outputCap": 128, "terminal": "stop",
            "inputTokens": 20, "outputTokens": 10, "visibleTextEvidence": "observed", "reviewed": True,
            "profileSha256": serving_profile_sha256(provider, "default", "Example/Model")}
        validate_model_metadata(model, evidence, "example-ai", "Example/Model", "default", "fixture", provider)
        self.assertEqual(model_for_wire(model, evidence)["capabilities"], {"streaming": True, "tools": True})
        for change in ({"base_url": "https://relay.example.ai/v1"},
                       {"compat": {"stream_usage": "include_usage"}}):
            with self.subTest(change=change), self.assertRaisesRegex(CatalogError, "current recipient and request profile"):
                validate_model_metadata(model, evidence, "example-ai", "Example/Model",
                                        "default", "fixture", {**provider, **change})
        evidence["stream"]["streamingConformance"]["visibleTextEvidence"] = "not_retained"
        self.assertEqual(model_for_wire(model, evidence)["capabilities"], {"tools": True})
        with self.assertRaisesRegex(CatalogError, "serving route and model"):
            validate_model_metadata(model, evidence, "example-ai", "Example/Model", "alt", "fixture")

    def test_tool_qualification_is_bound_to_recipient_and_wire_profile(self):
        provider = {"id": "example-ai", "protocol": "openai-chat",
                    "base_url": "https://api.example.ai/v1", "auth": {"mode": "bearer"}}
        model = {"capabilities": {"status": "advertised", "tools": True, "evidence_ref": "docs",
                                  "streaming": True, "streaming_evidence_ref": "stream",
                                  "tools_status": "verified", "tools_evidence_ref": "proof"},
                 "reasoning": {"status": "unverified"}, "cache": {"mode": "unverified"}}
        scoped = {"provider": "example-ai", "appliesTo": "Example/Model",
                  "metadataRoutes": ["default"]}
        evidence = {"docs": {**scoped, "method": "published_documentation"},
                    "stream": {**scoped, "method": "contract", "streamingConformance": {
                        "visibleTextEvidence": "observed",
                        "profileSha256": serving_profile_sha256(provider, "default", "Example/Model"),
                    }},
                    "proof": {**scoped, "method": "contract", "toolRoundTrip": {
                        "profileSha256": serving_profile_sha256(provider, "default", "Example/Model"),
                    }}}
        def validate(record):
            validate_model_metadata(model, evidence, "example-ai", "Example/Model",
                                    "default", "fixture", record)

        validate(provider)
        for changed in ({"base_url": "https://relay.example.ai/v1"}, {"auth": {"mode": "x-api-key"}},
                        {"model_overrides": [{"model": "Example/Model", "compat": {"stream_usage": "include_usage"}}]}):
            with self.subTest(changed=changed), self.assertRaisesRegex(CatalogError, "current recipient and request profile"):
                validate({**provider, **changed})

    def test_does_not_promote_a_capability_label_or_a_documentation_link(self):
        facts = {"provider": "example-ai", "appliesTo": "Example/Model", "metadataRoutes": ["default"]}
        evidence = {"inventory": {**facts, "method": "provider_api"},
                    "docs": {**facts, "method": "published_documentation"}}
        capabilities = {"status": "advertised", "tools": True, "evidence_ref": "inventory",
                        "tools_status": "documented", "tools_source_ref": "docs"}
        model = {"capabilities": capabilities, "reasoning": {"status": "unverified"},
                 "cache": {"mode": "unverified"}}
        def validate():
            validate_model_metadata(model, evidence, "example-ai", "Example/Model", "default", "fixture")

        validate()
        self.assertEqual(tool_calling_status(capabilities), "documented")
        self.assertEqual(model_for_wire(model, evidence)["capabilities"], {"tools": True})
        capabilities["tools_status"] = "verified"
        with self.assertRaisesRegex(CatalogError, "Tool status must agree"):
            validate()
        capabilities["tools_status"] = "documented"
        evidence["docs"]["metadataRoutes"] = ["other"]
        with self.assertRaisesRegex(CatalogError, "serving route and model"):
            validate()
        self.assertEqual(tool_calling_status({"status": "advertised", "tools": False}), "unverified")
        self.assertEqual(tool_calling_status({"status": "documented", "tools": False}), "unsupported")

    def test_rejects_a_gap_in_a_context_price_curve(self):
        row = {
            "evidence_ref": "price", "rates": [
                {"meter": "input_tokens", "amount": "0.25", "per": 1000000, "quantity_unit": "tokens"},
            ],
        }
        schedule, hold = normalize_prices(
            "example-ai", "default", "Example/Model",
            [("Global", "USD", [{**row, "max_input_tokens": 10}, {**row, "min_input_tokens": 12}])],
            {"price": {"effectiveFrom": "2026-12-06T00:00:00Z"}},
        )
        self.assertEqual((schedule, hold), ([], "incomplete_context_tiers"))

    def test_holds_unsafe_context_tier_thresholds(self):
        base = {
            "evidence_ref": "price", "rates": [
                {"meter": "input_tokens", "amount": "0.25", "per": 1000000, "quantity_unit": "tokens"},
            ],
        }
        for boundary in (2**53 - 1, 2**53):
            with self.subTest(boundary=boundary):
                rows = [{**base, "max_input_tokens": boundary - 1}, {**base, "min_input_tokens": boundary}]
                schedule, hold = normalize_prices("example-ai", "default", "Example/Model",
                                                  [("Global", "USD", rows)],
                                                  {"price": {"effectiveFrom": "2026-12-06T00:00:00Z"}})
                if boundary == 2**53 - 1:
                    self.assertIsNone(hold)
                    self.assertEqual(schedule[0]["contextTiers"][0]["minInputTokens"], boundary)
                else:
                    self.assertEqual((schedule, hold), ([], "context_threshold_range"))

    def test_lifecycle_requires_route_scoped_documentation_and_is_preserved(self):
        model = {"id": "Exact/Model", "status": "deprecated", "capabilities": {"status": "unverified"},
                 "reasoning": {"status": "unverified"}, "cache": {"mode": "unverified"}}
        evidence = {"lifecycle": {"provider": "example-ai", "appliesTo": "Exact/Model",
                                  "metadataRoutes": ["default"], "method": "published_documentation"}}
        with self.assertRaisesRegex(CatalogError, "serving route and model"):
            validate_model_metadata(model, evidence, "example-ai", "Exact/Model", "default", "fixture")
        model["lifecycle_evidence_ref"] = "lifecycle"
        with self.assertRaisesRegex(CatalogError, "serving route and model"):
            validate_model_metadata(model, evidence, "example-ai", "Exact/Model", "other", "fixture")
        validate_model_metadata(model, evidence, "example-ai", "Exact/Model", "default", "fixture")
        result = model_for_wire(model, evidence)
        self.assertEqual(result["status"], "deprecated")
        self.assertNotIn("lifecycle_evidence_ref", result)

    def test_normalizes_exact_source_timestamps_and_price_denominators(self):
        fixture = Path(__file__).resolve().parents[1] / "test" / "fixtures" / "example-catalog"
        with tempfile.TemporaryDirectory() as parent:
            source = Path(parent) / "catalog"
            shutil.copytree(fixture, source)
            evidence_path = source / "evidence" / "example-model-v1.json"
            evidence = json.loads(evidence_path.read_text())
            evidence.update(retrievedAt="2026-12-06T00:00:00.000000Z", effectiveFrom="2026-12-06T00:00:01.100000Z")
            evidence_path.write_text(json.dumps(evidence))
            model_path = source / "models" / "example-ai" / "chat-v1.toml"
            model_path.write_text(model_path.read_text() + """
[[price_observations]]
evidence_ref = "example-model-v1"
route = "default"
unit = "USD"
scope = "Example"
max_input_tokens = 10
effective_from = "2026-12-06T00:00:01.1Z"

[[price_observations.rates]]
meter = "input_tokens"
amount = "0.000000001"
per = 1000
quantity_unit = "tokens"

[[price_observations]]
evidence_ref = "example-model-v1"
route = "default"
unit = "USD"
scope = "Example"
min_input_tokens = 11

[[price_observations.rates]]
meter = "input_tokens"
amount = "0.000000002"
per = 1000
quantity_unit = "tokens"
""")
            bundle, report = normalize(source, "staging", 1, 1)
            self.assertEqual(report["priceHeld"], [])
            [price] = bundle["prices"]
            self.assertEqual(price["effectiveFrom"], "2026-12-06T00:00:01.100Z")
            self.assertEqual(price["rates"], [
                {"meter": "input_tokens", "amount": "0.000001", "per": 1000000, "quantityUnit": "tokens"},
            ])
            self.assertEqual(price["contextTiers"], [{"minInputTokens": 11, "rates": [
                {"meter": "input_tokens", "amount": "0.000002", "per": 1000000, "quantityUnit": "tokens"},
            ]}])
            [signed_evidence] = bundle["evidence"]
            self.assertEqual(signed_evidence["retrievedAt"], "2026-12-06T00:00:00Z")
            self.assertEqual(signed_evidence["effectiveFrom"], price["effectiveFrom"])
            self.assertEqual(report["sourceEvidenceRefs"][price["evidenceRef"]], "example-model-v1")

    def test_holds_unrepresentable_rates_and_times(self):
        rate = {"meter": "input_tokens", "amount": "1", "per": 1000000, "quantity_unit": "tokens"}
        start = "2026-12-06T00:00:01Z"
        for changes, timestamp, hold_reason in (
            ({"rates": [{**rate, "per": 3000000}]}, start, "rate_precision"),
            ({"rates": [{**rate, "quantity_unit": "characters"}]}, start, "incompatible_quantity_unit"),
            ({"rates": [{**rate, "amount": str(2**256)}]}, start, "rate_range"),
            ({"effective_from": "2026-12-06T00:00:00.000001Z"}, start, "timestamp_precision"),
            ({"effective_from": start}, "2026-12-06T00:00:00.000001Z", "timestamp_precision"),
            ({"effective_until": "2026-12-06T00:00:00Z"}, start, "invalid_effective_period"),
        ):
            with self.subTest(reason=hold_reason, changes=changes):
                row = {"evidence_ref": "price", "rates": [rate], **changes}
                result = normalize_prices("example-ai", "default", "Example/Model", [("Global", "USD", [row])],
                                          {"price": {"effectiveFrom": timestamp}})
                self.assertEqual(result, ([], hold_reason))
