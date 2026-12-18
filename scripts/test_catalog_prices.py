import json
import shutil
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from catalog_prices import CatalogError, audit, compare, compare_evidence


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
        self.model.write_text(
            'id = "example/chat"\n'
            '[capabilities]\nstatus = "unverified"\n'
            '[reasoning]\nstatus = "unverified"\n'
            '[cache]\nmode = "unverified"\n'
            + "\n".join(observations)
        )

    def test_supersession_requires_a_newer_held_quote_on_this_deployment(self):
        held = OBSERVATION.replace("rates =", "observation_only = true\nrates =")
        old = held + 'superseded_by = "refresh"\n'
        new = held.replace("price-source", "refresh")
        later = {**json.loads(self.source.read_text()), "id": "refresh", "retrievedAt": "2026-12-17T00:00:00Z"}
        refresh = self.root / "evidence/refresh.json"
        refresh.write_text(json.dumps(later))
        self.write_prices(old, new)
        self.assertEqual(audit(self.root)[0]["observations"], 2)
        for first, second in ((old, ""), (old, new.replace("true", "false")),
                              (old.replace("true", "false"), new), (old, new.replace("USD", "EUR"))):
            self.write_prices(first, second)
            with self.assertRaisesRegex(CatalogError, "later inspection-only quote"):
                audit(self.root)
        self.write_prices(old, new)
        refresh.write_text(json.dumps({**later, "retrievedAt": "2026-12-06T00:00:00Z"}))
        with self.assertRaisesRegex(CatalogError, "later inspection-only quote"):
            audit(self.root)

    def test_diff_keeps_rate_and_inspection_changes(self):
        self.write_prices(OBSERVATION)
        _, before, _ = audit(self.root)
        self.write_prices(OBSERVATION.replace('"0.25"', '"0.2500"'))
        _, after, _ = audit(self.root)
        self.assertEqual(compare(before, after), [])
        self.write_prices(OBSERVATION.replace('"0.25"', '"0.35"').replace("rates =", "observation_only = true\nrates ="))
        summary, after, _ = audit(self.root)
        self.assertEqual(summary["observationOnly"], 1)
        change, = compare(before, after)
        self.assertEqual(change["scope"], "Standard")
        self.assertEqual(change["before"][0]["rates"][0]["amount"], "0.25")
        self.assertEqual(change["after"][0]["rates"][0]["amount"], "0.35")
        self.assertTrue(change["after"][0]["observation_only"])

    def test_diff_surfaces_a_source_change_without_a_rate_change(self):
        self.write_prices(OBSERVATION)
        _, prices_before, evidence_before = audit(self.root)
        source = json.loads(self.source.read_text())
        source["sourceUrl"] = "https://example.com/revised-tariff"
        self.source.write_text(json.dumps(source))
        _, prices_after, evidence_after = audit(self.root)
        self.assertEqual(compare(prices_before, prices_after), [])
        change, = compare_evidence(evidence_before, evidence_after)
        self.assertEqual(change["id"], "price-source")
        self.assertEqual(change["after"]["sourceUrl"], source["sourceUrl"])

    def test_validates_source_reference_route_units_and_decimals(self):
        for incorrect, diagnostic in [
            (OBSERVATION.replace('"price-source"', '"missing"'), "Missing referenced"),
            (OBSERVATION.replace('"default"', '"other"'), "Invalid price route"),
            (OBSERVATION.replace('"USD"', '"CNY"'), "Non-USD observations"),
            (OBSERVATION.replace('"0.25"', '"2.5e-1"'), "decimal string"),
            (OBSERVATION.replace("1000000", "0"), "denominator"),
            (OBSERVATION.replace("rates =", "custom = 2026-12-06\nrates ="), "Unknown price observation field"),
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

    def test_conflicting_mixed_precision_requires_comparable_bounds(self):
        first = OBSERVATION.replace("rates =", 'starts_on = "2026-12-06"\nrates =')
        next_price = OBSERVATION.replace('"0.25"', '"0.50"').replace(
            "rates =", 'effective_from = "2026-12-06T00:00:00Z"\nrates ='
        )
        self.write_prices(first, next_price)
        with self.assertRaisesRegex(CatalogError, "Use comparable date bounds"):
            audit(self.root)

    def test_rejects_malformed_and_local_evidence_hosts(self):
        self.write_prices(OBSERVATION)
        source = json.loads(self.source.read_text())
        for value in ("https://example.com:bogus/prices", "https://ex%ample.com/prices", "https://localhost/prices"):
            with self.subTest(value):
                source["sourceUrl"] = value
                self.source.write_text(json.dumps(source))
                with self.assertRaisesRegex(CatalogError, "public HTTPS source URL"):
                    audit(self.root)

    def test_compares_an_archived_price_baseline_without_new_metadata(self):
        self.write_prices(OBSERVATION)
        with TemporaryDirectory() as folder:
            baseline = Path(folder) / "curation"
            shutil.copytree(self.root, baseline)
            old_model = baseline / self.model.relative_to(self.root)
            current = old_model.read_text()
            observations = current[current.index("[[price_observations]]"):]
            old_model.write_text('id = "example/chat"\n' + observations.replace('amount = "0.25"', 'amount = "0.20"'))
            completed = subprocess.run([
                sys.executable, "-B", str(Path(__file__).with_name("catalog_prices.py")),
                str(self.root), "--against", str(baseline),
            ], check=True, capture_output=True, text=True)
        result = json.loads(completed.stdout)
        self.assertEqual(result["baseline"], {"status": "valid"})
        self.assertEqual(result["summary"]["observations"], 1)
        self.assertEqual(len(result["changes"]), 1)

    def test_invalid_baseline_is_reported_separately_from_current_validation(self):
        self.write_prices(OBSERVATION)
        with TemporaryDirectory() as invalid:
            completed = subprocess.run([
                sys.executable, "-B", str(Path(__file__).with_name("catalog_prices.py")),
                str(self.root), "--against", invalid,
            ], check=True, capture_output=True, text=True)
        result = json.loads(completed.stdout)
        self.assertEqual(result["summary"]["observations"], 1)
        self.assertEqual(result["baseline"]["status"], "invalid")
        self.assertNotIn("changes", result)

    def test_rejects_duplicate_and_reserved_provider_route_ids(self):
        self.write_prices(OBSERVATION)
        provider = self.root / "providers" / "example-ai.toml"
        for named in ('[[routes]]\nid = "default"', '[[routes]]\nid = "alt"\n[[routes]]\nid = "alt"'):
            with self.subTest(named):
                provider.write_text('id = "example-ai"\n' + named)
                with self.assertRaisesRegex(CatalogError, "Duplicate route ID or explicit use"):
                    audit(self.root)
        provider.write_text('id = "example-ai"\n[[routes]]\nid = "a/b"\n')
        with self.assertRaisesRegex(CatalogError, "Invalid provider ID or routes"):
            audit(self.root)

    def test_exact_model_on_two_routes_has_two_independent_price_deployments(self):
        self.write_prices(OBSERVATION)
        provider = self.root / "providers" / "example-ai.toml"
        provider.write_text('id = "example-ai"\n[[routes]]\nid = "alt"\n')
        alt = self.model.with_name("chat-alt.toml")
        alt.write_text(self.model.read_text().replace('id = "example/chat"',
                       'id = "example/chat"\nroute = "alt"').replace('route = "default"',
                       'route = "alt"').replace('amount = "0.25"', 'amount = "0.75"'))
        with self.assertRaisesRegex(CatalogError, "Price evidence must match the serving route"):
            audit(self.root)
        source = json.loads(self.source.read_text())
        source["metadataRoutes"] = ["default", "alt"]
        self.source.write_text(json.dumps(source))
        summary, groups, _ = audit(self.root)
        self.assertEqual(summary["models"], 2)
        self.assertEqual(summary["pricedModels"], 2)
        self.assertEqual({key[2]: rows[0]["rates"][0]["amount"] for key, rows in groups.items()},
                         {"default": "0.25", "alt": "0.75"})
        alt.write_text(self.model.read_text())
        with self.assertRaisesRegex(CatalogError, "Duplicate model ID within this route"):
            audit(self.root)

    def test_rejects_an_unbounded_or_unreviewed_stream_conformance_record(self):
        self.write_prices(OBSERVATION)
        source = json.loads(self.source.read_text())
        source["metadataRoutes"] = ["default"]
        source["method"] = "contract"
        result = {"outputCap": 128, "terminal": "stop", "inputTokens": 20, "outputTokens": 10,
                  "visibleTextEvidence": "observed", "reviewed": True, "profileSha256": "a" * 64}
        for change in ({"outputCap": 513}, {"terminal": "tool_calls"}, {"inputTokens": None},
                       {"outputTokens": 129}, {"reviewed": False}, {"visibleTextEvidence": "advertised"},
                       {"profileSha256": None}):
            with self.subTest(change=change):
                source["streamingConformance"] = {**result, **change}
                self.source.write_text(json.dumps(source))
                with self.assertRaisesRegex(CatalogError, "reviewed bounded text-stream"):
                    audit(self.root)
        source["streamingConformance"] = result
        self.source.write_text(json.dumps(source))
        self.assertEqual(audit(self.root)[0]["models"], 1)

    def test_adjacent_utc_intervals_and_separate_meter_conditions_pass(self):
        base = OBSERVATION.replace("rates =", 'effective_until = "2026-12-06T00:00:00Z"\nrates =')
        next_price = OBSERVATION.replace('"0.25"', '"0.50"').replace(
            "rates =", 'effective_from = "2026-12-06T00:00:00Z"\nrates ='
        )
        separate = OBSERVATION.replace('"0.25"', '"3.25"').replace(
            'meter = "input_tokens"', 'meter = "cache_write_tokens", condition = "60-minute retention"'
        )
        self.write_prices(base, next_price, separate)
        summary, _, _ = audit(self.root)
        self.assertEqual(summary["observations"], 3)

    def test_duplicate_meter_conditions_fail(self):
        self.write_prices(OBSERVATION.replace(" }]", " }, { meter = \"input_tokens\", amount = \"0.30\", per = 1000000, quantity_unit = \"tokens\" }]"))
        with self.assertRaisesRegex(CatalogError, "Duplicate rate meter"):
            audit(self.root)


if __name__ == "__main__":
    unittest.main()
