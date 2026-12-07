from pathlib import Path
import unittest

from normalize_catalog import normalize, normalize_prices


class NormalizeCatalogTest(unittest.TestCase):
    def test_keeps_every_curated_deployment_and_qualifies_only_representable_rates(self):
        source = Path(__file__).resolve().parents[1] / "curation"
        bundle, report = normalize(source, "staging", 1, 1)
        self.assertEqual(bundle, normalize(source, "staging", 1, 1)[0])
        evren = next(provider for provider in bundle["providers"] if provider["id"] == "evren")
        self.assertTrue(evren["models"])
        self.assertTrue(any(row["provider"] == "openai" for row in bundle["prices"]))
        self.assertFalse(any(row["provider"] == "evren" for row in bundle["prices"]))
        priced = set()
        evidence = {row["id"]: row for row in bundle["evidence"]}
        for rate in bundle["prices"]:
            ref = "/".join((rate["provider"], rate["route"], rate["model"]))
            self.assertEqual(evidence[rate["evidenceRef"]]["appliesTo"], ref)
            priced.add(ref)
        held = {row["deployment"] for row in report["priceHeld"]}
        declared = {"/".join((provider["id"], model.get("route", "default"), model["id"]))
                    for provider in bundle["providers"] for model in provider["models"]}
        self.assertFalse(priced & held)
        self.assertEqual(priced | held, declared)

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
