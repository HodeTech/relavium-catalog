import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from compare_catalog import (CONTRACT, FIXTURES, REVIEW, ROOT, CatalogError, affected, checked_fixture,
                             compare, compare_seed, deployments, evaluate_readiness, index, prepare_contract, review_bundles)


class CatalogComparisonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.folder = Path(temporary.name)
        cls.pins = json.loads((REVIEW / "pins.json").read_bytes())
        cls.command = prepare_contract(cls.folder, cls.pins["contractSha256"])
        cls.baseline = checked_fixture("baseline.json.gz", cls.pins["baselineSha256"])
        cls.client = checked_fixture("client-review-v1.json.gz", cls.pins["clientSha256"])
        cls.pages = checked_fixture("pages.json.gz", cls.pins["pagesSha256"])
        cls.public = checked_fixture("providers.json", cls.pins["providersSha256"])
        # Golden expectations describe the pinned review cut, not the mutable
        # source tree, which can legitimately contain new unreviewed drafts.
        cls.current = copy.deepcopy(cls.baseline)
        bundle = cls.current["bundle"]
        cls.reviews = review_bundles(cls.folder, cls.command, [
            cls.baseline["bundle"], bundle, copy.deepcopy(bundle),
            {**bundle, "providers": cls.client["setup"]["providers"], "evidence": [], "prices": []},
        ])

    def report(self, current=None, reviews=None):
        return compare(self.baseline, current or self.current, self.client, self.pages,
                       self.public, copy.deepcopy(reviews or self.reviews), self.pins)

    def test_exact_review_cut_and_held_changes(self):
        report = self.report()
        self.assertEqual(report["unreviewed"], [])
        self.assertEqual(report["changes"], [])
        self.assertEqual(report["seed"]["status"], "absent")
        self.assertEqual(report["promotion"], "held")
        summary = report["summary"]
        self.assertEqual([summary[key] for key in ("draft", "selected", "pages", "setup", "excluded")],
                         [145, 107, 107, 107, 38])
        self.assertEqual([summary[key] for key in ("reviewedTools", "candidateTools", "heldDeclarations",
                                                 "exactToolProofs")], [40, 84, 44, 4])
        self.assertEqual(summary["rates"]["normalized_candidate_only"], 31)
        self.assertEqual(sum(summary["rates"].values()), 107)
        self.assertEqual(len(report["setupChanges"]), 44)
        self.assertTrue(all(item["changes"] == [{"field": "model.capabilities.tools", "before": None,
                                                  "after": True}] for item in report["setupChanges"]))
        self.assertEqual(report["build"]["normalized"]["sha256"],
                         "9880d16dcef3d35d09d9afc991297d8cce8e83dfb54cc75b8505996260bf960d")

    def test_tampering_duplicate_tuples_and_compression_drift_fail(self):
        with self.assertRaisesRegex(CatalogError, "digest"):
            checked_fixture("pages.json.gz", "0" * 64)
        with self.assertRaisesRegex(CatalogError, "Duplicate"):
            index([{"provider": "a", "id": "Lab/Model"},
                   {"provider": "a", "route": "default", "id": "Lab/Model"}])
        reviews = copy.deepcopy(self.reviews)
        reviews[2]["gzip"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(CatalogError, "compressed"):
            self.report(reviews=reviews)

    def test_drift_in_selection_tariffs_evidence_and_effective_controls_blocks(self):
        for field in ("selection", "prices", "evidence", "compat", "base_url", "auth", "limits", "status"):
            with self.subTest(field=field):
                current = copy.deepcopy(self.current)
                reviews = copy.deepcopy(self.reviews)
                if field == "selection":
                    current["selection"].pop()
                elif field == "prices":
                    current["bundle"]["prices"][0]["rates"][0]["amount"] = "1.234"
                elif field == "evidence":
                    current["evidence"]["new"] = "0" * 64
                elif field == "compat":
                    for review in reviews[1:3]:
                        review["profiles"][0]["compat"]["tool_strict"] = True
                elif field in ("limits", "status"):
                    current["bundle"]["providers"][0]["models"][0][field] = (
                        {"context_tokens": 123} if field == "limits" else "retired")
                else:
                    current["bundle"]["providers"][0][field] = (
                        {"mode": "none"} if field == "auth" else "https://alternate.example.net")
                self.assertTrue(self.report(current, reviews)["unreviewed"])

    def test_default_and_discovery_only_destinations_survive_without_any_attached_model(self):
        changed = copy.deepcopy(self.current)
        provider = next(p for p in changed["bundle"]["providers"] if p["id"] == "openai")
        self.assertTrue(all(model["route"] == "responses" for model in provider["models"]))
        provider["base_url"] = "https://other.example.org/v1"
        report = self.report(changed)
        self.assertTrue(report["unreviewed"])
        self.assertEqual(report["changes"], [])
        for scope in ("draft", "setup"):
            self.assertEqual(report["connectionChanges"][scope][0]["field"], "openai.routes.default.base_url")
        seed = {"bundle": self.current["bundle"], "profiles": self.reviews[1]["profiles"],
                "identity": {}, "descriptor": {}, "revocations": []}
        diff = compare_seed(seed, changed, self.reviews[1]["profiles"])
        self.assertEqual(diff["connectionChanges"][0]["field"], "openai.routes.default.base_url")
        plain = {"providers": [{"id": "discovery", "base_url": "https://example.org"}]}
        self.assertEqual(deployments(plain, []), {})

    def test_billing_applies_to_all_routes_in_setup_draft_and_verified_seed(self):
        changed = copy.deepcopy(self.current)
        provider = next(p for p in changed["bundle"]["providers"] if p["id"] == "evren")
        provider["billing"] = {"class": "metered", "unit": "USD"}
        review = review_bundles(self.folder, self.command, [changed["bundle"]])[0]
        original = self.reviews[1]["profiles"]
        seed = {"bundle": self.current["bundle"], "profiles": original,
                "identity": {}, "descriptor": {}, "revocations": []}
        seed_diff = compare_seed(seed, changed, review["profiles"])
        report = self.report(changed, [self.reviews[0], review, review, self.reviews[3]])
        self.assertTrue(report["unreviewed"])
        for changes in (report["changes"], report["setupChanges"], seed_diff["changes"]):
            impacted = [item for item in changes if item["deployment"][0] == "evren"]
            self.assertEqual(len(impacted), 5)
            for row in impacted:
                self.assertEqual(row["kind"], "runtime")
                self.assertEqual({c["field"] for c in row["changes"] if c["field"].startswith("billing.")},
                                 {"billing.class", "billing.unit"})

        provider["billing"] = {"class": "credits", "description": "Public label"}
        display = compare_seed(seed, changed, original)["changes"]
        self.assertEqual(len(display), 5)
        self.assertTrue(all(row["kind"] == "display" and not row["dependentProofs"] for row in display))

    def test_shared_patch_changes_two_routes_but_leaves_case_variant_and_prices_alone(self):
        samples = json.loads((CONTRACT / "catalog-bundle-v1.cases.json").read_bytes())
        original = next(row["payload"] for row in samples if row["subject"] == "review" and row["valid"])
        provider = original["providers"][0]
        provider["routes"][0].update(protocol="openai-chat", compat={"output_field": "max_completion_tokens"})
        provider["models"].append({"id": "lab/Model"})
        changed = copy.deepcopy(original)
        changed["providers"][0]["model_overrides"] = [{"model": "Lab/Model", "compat": {"system_role": "developer"}}]
        old, new = review_bundles(self.folder, self.command, [original, changed])
        before = deployments(original, old["profiles"])
        after = deployments(changed, new["profiles"])
        changes = affected(before, after)
        self.assertEqual([item["deployment"][1:] for item in changes],
                         [["default", "Lab/Model"], ["responses", "Lab/Model"]])
        self.assertEqual([len(item["dependentProofs"]) for item in changes], [1, 0])
        self.assertTrue(all({"field": "profile.compat.system_role", "before": "system", "after": "developer"}
                            in item["changes"] for item in changes))
        self.assertEqual(original["prices"], changed["prices"])
        self.assertEqual(original["evidence"], changed["evidence"])
        display = copy.deepcopy(before)
        display[("catalog-fixture", "default", "lab/Model")]["display"]["name"] = "New label"
        self.assertEqual([row["kind"] for row in affected(before, display)], ["display"])

    def test_stale_proof_does_not_produce_a_transfer(self):
        samples = json.loads((CONTRACT / "catalog-bundle-v1.cases.json").read_bytes())
        stale = next(row["payload"] for row in samples if row["subject"] == "review" and not row["valid"])
        source, destination = self.folder / "stale.json", self.folder / "invalid.gz"
        source.write_text(json.dumps(stale))
        result = subprocess.run(["node", "--experimental-strip-types", ROOT / "scripts/catalog-artifacts.ts",
                                 "build", source, destination, "gzip", "--contract", self.folder,
                                 "--contract-sha256", self.pins["contractSha256"]], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"Stale tool proof", result.stderr)
        self.assertFalse(destination.exists())

    def test_signed_exchange_is_checked_before_seed_projection(self):
        fixture = FIXTURES / "signed-runtime-v1"
        clock = "data:text/javascript,Date.now=()=>Date.parse('2026-12-06T12:00:00Z')"
        command = [self.command[0], "--import", clock, *self.command[1:], "--seed", fixture / "offline.json"]
        seed = json.loads(subprocess.check_output([*command, fixture / "roots.json", "0.2.0"]))
        comparison = compare_seed(seed, self.current, self.reviews[1]["profiles"])
        self.assertEqual(comparison["identity"]["manifestSha256"],
                         "3ed719646e8bb5fdc9d5a7b9d1735af12ea966be64a4763fa6329d9006ebcd4a")
        self.assertTrue(comparison["changes"])
        wrong = subprocess.run([*command, FIXTURES / "signed-v1/roots.json", "0.2.0"], capture_output=True)
        self.assertNotEqual(wrong.returncode, 0)
        self.assertEqual(wrong.stdout, b"")

    def test_readiness_depends_on_all_review_observations(self):
        ready = {"unreviewed": [], "setupChanges": [],
                 "summary": {"selected": 1, "rates": {"normalized_candidate_only": 1}},
                 "seed": {"status": "verified_exchange", "changes": [], "connectionChanges": []}}
        self.assertEqual(evaluate_readiness(ready)["promotion"], "ready_for_review")
        for change, reason in [
            ({"unreviewed": ["different limits"]}, "unreviewed_changes"),
            ({"setupChanges": ["tools"]}, "setup_mismatch"),
            ({"seed": {"status": "absent"}}, "missing_verified_seed"),
            ({"seed": {"status": "verified_exchange", "changes": ["rate"]}}, "seed_mismatch"),
            ({"summary": {"selected": 0, "rates": {}}}, "price_coverage"),
        ]:
            result = evaluate_readiness({**ready, **change})
            self.assertEqual(result["holds"], [reason])
            self.assertEqual(result["promotion"], "held")

    def test_readiness_gate_keeps_known_holds_out_of_promotion(self):
        result = subprocess.run([sys.executable, "-B", ROOT / "scripts/compare_catalog.py", ROOT / "curation",
                                 "--require-ready"], capture_output=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(b"offline floor", result.stderr)
        self.assertEqual(json.loads(result.stdout)["promotion"], "held")
