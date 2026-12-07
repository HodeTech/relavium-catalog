from hashlib import sha256
from pathlib import Path
import unittest

from catalog_prices import CatalogError, serving_profile_sha256, validate_model_metadata
from normalize_catalog import model_for_wire, normalize, normalize_prices


class NormalizeCatalogTest(unittest.TestCase):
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
            "gemma-4-31b": {"streaming": True},
            "glm-5.3": {"streaming": True},
            "qwen3-vl-30b": {"streaming": True},
            "qwen3.8-flash-next": {"streaming": True},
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
            {"tool-round-trip-" + sha256(b"evren/default/deepseek-v4.1-flash").hexdigest():
             ("evren/default/deepseek-v4.1-flash", "contract")},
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
        self.assertEqual(bedrock["us.zai.glm-5.4"]["reasoning"]["effortValues"], ["low", "high", "highest"])
        self.assertFalse(any("reasoning" in row for row in providers["evren"]["models"]))
        self.assertFalse(any("reasoning" in row for row in providers["openrouter"]["models"]))
        for provider in providers.values():
            for row in provider["models"]:
                self.assertNotIn("cache", row)
                self.assertNotIn("status", row.get("capabilities", {}))
                self.assertNotIn("status", row.get("reasoning", {}))
                self.assertNotIn("effortAliases", row.get("reasoning", {}))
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
                                  "tools_evidence_ref": "proof"},
                 "reasoning": {"status": "unverified"}, "cache": {"mode": "unverified"}}
        scoped = {"provider": "example-ai", "appliesTo": "Example/Model",
                  "metadataRoutes": ["default"]}
        evidence = {"docs": {**scoped, "method": "published_documentation"},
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
