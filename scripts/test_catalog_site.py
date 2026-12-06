import json
from pathlib import Path
import tempfile
import unittest

from build_catalog_site import ASSETS, ROOT, build, price_for_browser
from catalog_prices import CatalogError, audit


class CatalogSiteTests(unittest.TestCase):
    def test_preserves_integer_quantities_beyond_javascript_safe_range(self):
        amount = 9007199254740993
        source = {"min_input_tokens": amount, "rates": [{"per": amount}]}
        projected = price_for_browser(source)
        self.assertEqual(projected["min_input_tokens"], "9007199254740993")
        self.assertEqual(projected["rates"][0]["per"], "9007199254740993")
        self.assertEqual(source["rates"][0]["per"], amount)

    def test_synthetic_build_contains_only_expected_files_and_synthetic_data(self):
        with tempfile.TemporaryDirectory() as parent:
            first, second = (Path(parent) / name for name in ("first", "second"))
            demo = build(first)
            build(second)
            self.assertEqual({p.name for p in first.iterdir()}, {*ASSETS, "catalog.json"})
            for name in (*ASSETS, "catalog.json"):
                self.assertEqual((first / name).read_bytes(), (second / name).read_bytes())
            self.assertEqual(demo["mode"], "demo")
            self.assertTrue(all("sourceUrl" not in row for row in demo["sources"].values()))
            self.assertTrue(all(row["method"] == "synthetic" for row in demo["sources"].values()))
            with self.assertRaisesRegex(CatalogError, "new output directory"):
                build(first, ROOT / "curation")

    def test_draft_projects_audited_routes_and_prices_without_connection_settings(self):
        source = ROOT / "curation"
        summary, _groups, evidence = audit(source)
        with tempfile.TemporaryDirectory() as parent:
            output = Path(parent) / "site"
            build(output, source)
            data = json.loads((output / "catalog.json").read_text(encoding="utf-8"))
            self.assertEqual(data["mode"], "draft")
            self.assertEqual(len(data["providers"]), summary["providers"])
            self.assertEqual(len(data["models"]), summary["models"])
            self.assertEqual(sum(len(model["prices"]) for model in data["models"]), summary["observations"])
            self.assertEqual(set(data["sources"]), set(evidence))
            for provider in data["providers"]:
                self.assertEqual(set(provider), {"id", "name", "docs", "routes"})
                self.assertTrue(all(set(route) == {"id", "protocol"} for route in provider["routes"]))
            for model in data["models"]:
                for price in model["prices"]:
                    self.assertEqual(price["route"], model["route"])
                    self.assertIn(price["evidence_ref"], data["sources"])

    def test_invalid_source_leaves_no_visible_or_partial_output(self):
        with tempfile.TemporaryDirectory() as parent:
            output = Path(parent) / "site"
            with self.assertRaises(CatalogError):
                build(output, Path(parent) / "invalid-source")
            self.assertEqual(list(Path(parent).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
