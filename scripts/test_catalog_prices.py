import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from catalog_prices import CatalogError, audit, compare


OBSERVATION = """
[[price_observations]]
evidence_ref = "price-source"
route = "default"
unit = "USD"
scope = "Standard"
rates = [{ meter = "input_tokens", amount = "0.25", per = 1000000, quantity_unit = "tokens" }]
"""


class CatalogPriceTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        (self.root / "providers").mkdir()
        (self.root / "models" / "example-ai").mkdir(parents=True)
        (self.root / "evidence").mkdir()
        (self.root / "providers" / "example-ai.toml").write_text('id = "example-ai"\n')
        self.model = self.root / "models" / "example-ai" / "chat.toml"
        self.source = self.root / "evidence" / "price-source.json"
        self.source.write_text(json.dumps({
            "id": "price-source", "provider": "example-ai", "appliesTo": "example/chat",
            "sourceUrl": "https://example.com/pricing",
            "retrievedAt": "2026-12-06T00:00:00Z", "effectiveFrom": "2026-12-01T12:00:00Z",
            "method": "published_documentation",
        }))

    def write_prices(self, *observations):
        self.model.write_text('id = "example/chat"\n' + "\n".join(observations))

    def test_diff_keeps_rate_and_inspection_changes(self):
        self.write_prices(OBSERVATION)
        _, before = audit(self.root)
        self.write_prices(OBSERVATION.replace('"0.25"', '"0.2500"'))
        _, after = audit(self.root)
        self.assertEqual(compare(before, after), [])
        self.write_prices(OBSERVATION.replace('"0.25"', '"0.35"').replace("rates =", "observation_only = true\nrates ="))
        summary, after = audit(self.root)
        self.assertEqual(summary["observationOnly"], 1)
        change, = compare(before, after)
        self.assertEqual(change["scope"], "Standard")
        self.assertEqual(change["before"][0]["rates"][0]["amount"], "0.25")
        self.assertEqual(change["after"][0]["rates"][0]["amount"], "0.35")
        self.assertTrue(change["after"][0]["observation_only"])

    def test_validates_source_reference_route_units_and_decimals(self):
        for incorrect, diagnostic in [
            (OBSERVATION.replace('"price-source"', '"missing"'), "Missing referenced"),
            (OBSERVATION.replace('"default"', '"other"'), "Invalid price route"),
            (OBSERVATION.replace('"USD"', '"CNY"'), "Non-USD observations"),
            (OBSERVATION.replace('"0.25"', '"2.5e-1"'), "decimal string"),
            (OBSERVATION.replace("1000000", "0"), "denominator"),
        ]:
            with self.subTest(diagnostic):
                self.write_prices(incorrect)
                with self.assertRaisesRegex(CatalogError, diagnostic):
                    audit(self.root)

    def test_empty_or_overlapping_date_bounds_fail(self):
        self.write_prices(OBSERVATION.replace("rates =", 'starts_on = ""\nrates ='))
        with self.assertRaisesRegex(CatalogError, "Invalid starts_on"):
            audit(self.root)
        self.write_prices(
            OBSERVATION.replace("rates =", 'ends_on = "2026-12-06"\nrates ='),
            OBSERVATION.replace('"0.25"', '"0.50"').replace("rates =", 'starts_on = "2026-12-06"\nrates ='),
        )
        with self.assertRaisesRegex(CatalogError, "Conflicting price intervals"):
            audit(self.root)

    def test_adjacent_utc_intervals_and_separate_meter_conditions_pass(self):
        base = OBSERVATION.replace("rates =", 'effective_until = "2026-12-06T00:00:00Z"\nrates =')
        next_price = OBSERVATION.replace('"0.25"', '"0.50"').replace(
            "rates =", 'effective_from = "2026-12-06T00:00:00Z"\nrates ='
        )
        separate = OBSERVATION.replace('"0.25"', '"3.25"').replace(
            'meter = "input_tokens"', 'meter = "cache_write_tokens", condition = "60-minute retention"'
        )
        self.write_prices(base, next_price, separate)
        summary, _ = audit(self.root)
        self.assertEqual(summary["observations"], 3)

    def test_duplicate_meter_conditions_fail(self):
        self.write_prices(OBSERVATION.replace(" }]", " }, { meter = \"input_tokens\", amount = \"0.30\", per = 1000000, quantity_unit = \"tokens\" }]"))
        with self.assertRaisesRegex(CatalogError, "Duplicate rate meter"):
            audit(self.root)


if __name__ == "__main__":
    unittest.main()
