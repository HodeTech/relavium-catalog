import base64
import copy
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest

from build_catalog_site import project_source
from compare_catalog import (CONTRACT, FIXTURES, REVIEW, ROOT, CatalogError, add_limit_evidence, affected, checked_fixture,
                             compare, compare_seed, deployment, deployments, digest, evaluate_readiness, field_changes,
                             index, native_inventory, packaged_features, prepare_contract, recorded_sequence,
                             review_bundles, reviewed_existing_rows, reviewed_prices, run, setup_metadata, snapshot)
from native_floor import compare_native, control_changes, flat_rates


class CatalogComparisonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.folder = Path(temporary.name)
        # Keep the original review of the 1/3 -> 1/4 delta reproducible.
        cls.pins = json.loads((REVIEW / "1-3/pins.json").read_bytes())
        cls.command = prepare_contract(cls.folder, cls.pins["contractSha256"])
        cls.baseline = checked_fixture("1-3/baseline.json.gz", cls.pins["baselineSha256"])
        cls.client = checked_fixture("1-3/client-review-v1.json.gz", cls.pins["clientSha256"])
        cls.pages = checked_fixture("1-3/pages.json.gz", cls.pins["pagesSha256"])
        cls.public = checked_fixture("1-3/providers.json", cls.pins["providersSha256"])
        cls.current = checked_fixture("baseline.json.gz", cls.pins["browserUpdate"]["candidateSha256"])
        _, cls.native = native_inventory(cls.pins)
        bundle = cls.current["bundle"]
        cls.reviews = review_bundles(cls.folder, cls.command, [
            cls.baseline["bundle"], bundle, bundle,
            {**bundle, "providers": cls.client["setup"]["providers"], "evidence": [], "prices": []},
        ])

    def report(self, current=None, reviews=None):
        return compare(self.baseline, current or self.current, self.client, self.pages,
                       self.public, copy.deepcopy(reviews or self.reviews), self.pins)

    def stable_report(self):
        # Reproduce the historical release against its pinned source and client.
        # The browser additions must remain outside that signed generation.
        pins = {key: value for key, value in self.pins.items() if key != "browserUpdate"}
        reviews = [self.reviews[0]] * 3 + [self.reviews[3]]
        return compare(self.baseline, self.baseline, self.client, self.pages,
                       self.public, copy.deepcopy(reviews), pins)

    def archived_evidence(self, source, pages):
        # In 1/3 and 1/4 price evidence was disjoint from setup metadata.
        bundle = source["bundle"]
        prices = {price["evidenceRef"] for price in bundle["prices"]}
        selected = {row["id"]: row for row in bundle["evidence"] if row["id"] not in prices}
        evidence = {}
        for ref in pages["sources"]:
            record = json.loads((ROOT / "curation/evidence" / (ref + ".json")).read_bytes())
            self.assertEqual(digest(record), source["evidence"][ref])
            evidence[ref] = record
        policy = tomllib.loads((ROOT / "curation/browser-publication.toml").read_text())
        add_limit_evidence(selected, pages, evidence, policy)
        return list(selected.values())

    def test_client_features_preserve_omissions_and_known_absences(self):
        sparse = {"provider": "lab", "route": "default", "id": "demo", "limits": {}, "prices": []}
        self.assertEqual(packaged_features(sparse), {k: v for k, v in sparse.items() if k != "limits"})
        known = packaged_features({**sparse, "reasoning": {"status": "no_reasoning_parameter"},
                                   "capabilities": {"vision": False}})
        self.assertEqual(known["reasoning"], "no_reasoning_parameter")
        self.assertIs(known["vision"], False)
        self.assertNotIn("tools", known)
        self.assertNotIn("cache", known)
        restricted = {"status": "documented", "effortValues": ["low", "high"],
                      "toggle": True, "toggleEffortValues": ["low"]}
        self.assertNotIn("toggle", packaged_features({**sparse, "reasoning": restricted}))

    def test_public_effort_restrictions_survive_projection_before_cli_comparison(self):
        root = ROOT / "curation"
        policy = tomllib.loads((root / "browser-publication.toml").read_text())
        published = project_source(root, policy)
        row = index(published["models"])["anthropic", "default", "claude-haiku-5-5"]
        self.assertTrue(row["reasoning"]["toggle"])
        self.assertEqual(row["reasoning"]["toggleEffortValues"], ["low", "medium", "high"])
        projected = packaged_features(row)
        self.assertEqual(projected["effortValues"], row["reasoning"]["effortValues"])
        self.assertNotIn("toggle", projected)

    def test_browser_parallel_claims_are_pinned_outside_the_cli_feature_schema(self):
        pages = copy.deepcopy(self.pages)
        row = next(row for row in pages["models"] if row["capabilities"].get("parallelTools") is False)
        key = (row["provider"], row["route"], row["id"])
        self.assertNotIn("parallelTools", index(self.client["setup"]["features"])[key])
        for change in ("browser", "client"):
            with self.subTest(change=change):
                client = copy.deepcopy(self.client)
                if change == "browser":
                    row["capabilities"]["parallelTools"] = True
                else:
                    index(client["setup"]["features"])[key]["parallelTools"] = True
                report = compare(self.baseline, self.current, client, pages if change == "browser" else self.pages,
                                 self.public, copy.deepcopy(self.reviews), self.pins)
                self.assertIn("unreviewed_changes", report["holds"])
                self.assertTrue(any("client capability inventory" in note for note in report["unreviewed"]))

    def test_stable_setup_contains_only_approved_metadata(self):
        evidence = self.archived_evidence(self.baseline, self.pages)
        report = self.stable_report()
        self.assertEqual(report["unreviewed"], [])
        next_sequence = recorded_sequence(ROOT / "releases/stable") + 1
        bundle = setup_metadata(self.baseline, self.client, report, next_sequence, evidence)
        self.assertEqual(bundle["sequence"], next_sequence)
        self.assertEqual(report["promotion"], "held")
        self.assertEqual(bundle["prices"], [])
        self.assertEqual(bundle["changes"], [])
        ids = {"/".join((row["provider"], row["route"], row["model"])) for row in self.baseline["selection"]}
        self.assertEqual(len(ids), 136)
        self.assertEqual({row["appliesTo"] for row in bundle["evidence"]}, ids)
        self.assertEqual(len({row["id"] for row in bundle["evidence"]}), 353)
        self.assertEqual(len([row for row in bundle["evidence"] if row["provider"] == "evren"
                              and row["sourceUrl"] == "https://api.ssyz.org.tr/api/v1/public/llm-stats"]), 5)
        self.assertEqual(len([row for row in bundle["evidence"] if row["id"].startswith("tool-")]), 4)
        self.assertEqual(len(self.reviews[0]["profiles"]), 174)
        self.assertEqual(len(self.reviews[1]["profiles"]), 176)
        self.assertEqual(len(review_bundles(self.folder, self.command, [bundle])[0]["profiles"]), len(ids))
        archive = json.loads((ROOT / "releases/stable/1-3/offline.json").read_bytes())
        self.assertEqual(json.loads(gzip.decompress(base64.b64decode(archive["bundle"], validate=True))),
                         {**bundle, "sequence": 3})

    def test_stable_setup_fails_closed_on_unreviewed_scope_or_changed_connection(self):
        evidence = self.archived_evidence(self.baseline, self.pages)
        with self.assertRaisesRegex(CatalogError, "Resolve all selection"):
            setup_metadata(self.current, self.client, self.report(), 4, evidence)
        report = self.stable_report()
        for hold in ("unreviewed_changes", "setup_mismatch", "browser_only_additions", "seed_withdrawals"):
            with self.subTest(hold=hold), self.assertRaisesRegex(CatalogError, "Resolve all selection"):
                setup_metadata(self.baseline, self.client, {"holds": [hold]}, 1, evidence)
        with self.assertRaisesRegex(CatalogError, "Invalid sequence"):
            setup_metadata(self.baseline, self.client, report, 0, evidence)
        latest = recorded_sequence(ROOT / "releases/stable")
        for sequence in (latest - 1, latest):
            with self.assertRaisesRegex(CatalogError, "above all recorded"):
                setup_metadata(self.baseline, self.client, report, sequence, evidence)
        changed = copy.deepcopy(self.baseline)
        changed["bundle"]["providers"][0]["base_url"] = "https://other.example.test/v1"
        with self.assertRaisesRegex(CatalogError, "Setup differs"):
            setup_metadata(changed, self.client, report, latest + 1, evidence)
        with self.assertRaisesRegex(CatalogError, "Missing deployment evidence"):
            setup_metadata(self.baseline, self.client, report, latest + 1, [])

    def test_pinned_baseline_reproduces_approved_setup_without_expanding_price_scope(self):
        pins = json.loads((REVIEW / "pins.json").read_bytes())
        update = self.pins["browserUpdate"]
        self.assertEqual(pins["clientSha256"], update["candidateClientSha256"])
        self.assertEqual(pins["baselineSha256"], update["candidateSha256"])
        self.assertEqual(pins["pagesSha256"], update["projectionSha256"])
        client = checked_fixture("client-review-v1.json.gz", pins["clientSha256"])
        pages = checked_fixture("pages.json.gz", pins["pagesSha256"])
        public = checked_fixture("providers.json", pins["providersSha256"])
        sequence = recorded_sequence(ROOT / "releases/stable") + 1
        reviews = [self.reviews[1]] * 3 + review_bundles(self.folder, self.command, [
            {**self.current["bundle"], "providers": client["setup"]["providers"], "evidence": [], "prices": []},
        ])
        report = compare(self.current, self.current, client, pages, public, reviews,
                         {key: value for key, value in pins.items() if key != "browserUpdate"})
        self.assertEqual(report["unreviewed"], [])
        self.assertEqual(report["setupChanges"], [])
        self.assertEqual(report["connectionChanges"], {"draft": [], "setup": []})
        self.assertEqual(report["summary"]["setup"], 138)
        self.assertEqual(report["summary"]["exactToolProofs"], 4)
        self.assertEqual(report["browserOnlyAdditions"], [])
        self.assertEqual(set(report["holds"]), {"native_floor", "missing_verified_seed", "price_coverage",
                                                "stream_coverage", "tool_coverage"})
        bundle = setup_metadata(self.current, client, report, sequence, self.archived_evidence(self.current, pages))
        self.assertEqual(len(review_bundles(self.folder, self.command, [bundle])[0]["profiles"]), 138)
        self.assertEqual(bundle["sequence"], sequence)
        self.assertEqual(bundle["prices"], [])
        self.assertEqual(len(bundle["evidence"]), 355)
        self.assertEqual(len({row["appliesTo"] for row in bundle["evidence"]}), 138)
        archive = json.loads((ROOT / "releases/stable/1-4/offline.json").read_bytes())
        self.assertEqual(json.loads(gzip.decompress(base64.b64decode(archive["bundle"], validate=True))),
                         {**bundle, "sequence": 4})

    def test_browser_review_retains_unlisted_rows_and_holds_setup(self):
        pins = json.loads((REVIEW / "pins.json").read_bytes())
        update = pins["browserUpdate"]
        report = run(ROOT / "curation", pins)
        self.assertEqual(report["unreviewed"], [])
        self.assertEqual(report["browserOnlyAdditions"], update["additions"])
        self.assertEqual(report["browserOnlyRemovals"], update["removals"])
        self.assertEqual(report["removedFromSource"], [])
        self.assertFalse(report["connectionChanges"]["draft"])
        self.assertEqual(report["connectionChanges"]["setup"], [
            {"field": f"evren.overrides.{model}.{field}", "before": value, "after": None}
            for model in ("gemma-4-31b", "glm-5.3")
            for field, value in (("compat.error_profile", "evren"), ("compat.stream_usage", "include_usage"),
                                 ("compat.usage_layout", "evren"), ("model", model))])
        self.assertIn("setup_connection_mismatch", report["holds"])
        self.assertEqual(len(report["setupChanges"]), 179)
        deepseek = ["openrouter", "default", "deepseek/deepseek-v4.1-flash-1214"]
        self.assertNotIn(deepseek, [item["deployment"] for item in report["setupChanges"]])
        self.assertEqual(len(report["changes"]), 241)
        self.assertEqual(report["summary"]["missingFacts"]["publishedMaximumOutput"], 12)
        self.assertEqual(report["summary"]["missingFacts"]["reasoningControls"], 19)
        self.assertEqual(report["summary"]["missingFacts"]["cacheMode"], 21)
        self.assertEqual(report["summary"]["exactTextStreams"], 3)
        self.assertEqual(report["summary"]["missingFacts"]["toolCalling"], 9)
        self.assertEqual(report["summary"]["candidateTools"], 143)
        all_drafts = report["summary"]["allDrafts"]
        self.assertEqual(all_drafts["missingFacts"]["reasoningControls"], 22)
        self.assertEqual(all_drafts["missingFacts"]["cacheMode"], 29)
        self.assertEqual(all_drafts["unreportedCapabilities"]["streaming"], 4)
        self.assertNotIn("streaming", report["summary"]["unreportedCapabilities"])
        self.assertEqual(sum(not row["hasPriceObservation"] for row in report["coverage"]), 9)
        bedrock = [row for row in report["coverage"] if row["deployment"][:2] == ["amazon-bedrock", "responses"]]
        self.assertEqual(len(bedrock), 13)
        for row in bedrock:
            self.assertEqual(row["toolClaim"], "documented")
            self.assertFalse(row["toolProof"])
            self.assertNotIn("audio_input", row["unreportedCapabilities"])
        self.assertIn("stream_coverage", report["holds"])
        self.assertIn("tool_coverage", report["holds"])
        self.assertEqual(report["qualification"]["browser_only"],
                         {"deployments": 63, "rateCandidates": 0, "streamRecords": 0, "toolProofs": 0})
        self.assertEqual(report["qualification"]["removed_from_selection"]["deployments"], 7)
        self.assertEqual(report["summary"]["draft"], 242)
        self.assertEqual(report["summary"]["selected"], 194)
        self.assertEqual(len(report["coverage"]), 242)
        early = ["subq", "default", "subq-savant-1.5"]
        beta = ["xai", "default", "grok-5-beta"]
        self.assertEqual(update["draftAdditions"], [["openrouter", "default", "moonshotai/kimi-k3:tee"], early, beta])
        grok = next(r for r in report["coverage"] if r["deployment"] == beta)
        self.assertFalse(grok["selected"])
        self.assertEqual(grok["limits"]["default_output_tokens"], 128000)
        self.assertNotIn("max_output_tokens", grok["limits"])
        self.assertIn("enterprise", grok["requestGuidance"]["access"]["note"])
        draft = next(r for r in report["coverage"] if r["deployment"] == early)
        self.assertEqual(draft["distribution"], "source_only")
        self.assertIn("access", draft["requestGuidance"])
        self.assertIn("outputBudget", draft["requestGuidance"])
        archived = [row for row in report["coverage"] if "availability" in row.get("requestGuidance", {})]
        self.assertEqual(len(archived), 10)
        self.assertTrue(all(not row["selected"] for row in archived))
        self.assertEqual(report["summary"]["exactToolProofs"], 3)
        legacy, = [r for r in archived if r["deployment"] == ["evren", "default", "gemma-4-31b"]]
        self.assertTrue(legacy["toolProof"])
        self.assertEqual(legacy["toolProof"], legacy["packagedToolProof"])
        gemma, = [r for r in report["coverage"] if r["deployment"] == ["evren", "default", "gemma-4-26b-moe"]]
        self.assertTrue(gemma["selected"])
        self.assertFalse(gemma["toolProof"])
        self.assertEqual(gemma["stream"], "missing")
        self.assertEqual(all_drafts["missingFacts"]["publishedMaximumOutput"], 13)
        self.assertEqual(all_drafts["unreportedCapabilities"]["audio_input"], 39)
        self.assertEqual(all_drafts["unreportedCapabilities"]["video_input"], 26)
        self.assertEqual(all_drafts["unreportedCapabilities"]["structured_output"], 14)
        self.assertEqual(all_drafts["unreportedCapabilities"]["parallel_tools"], 97)
        self.assertEqual(sum("routing" in row for row in report["coverage"]), 67)
        for row in report["coverage"]:
            if row["selected"]:
                self.assertNotEqual(row["hasPriceObservation"], "billingBasis" in row)
                expected = {"toolCalling", "reasoningControls", "cacheMode"}.intersection(row["missingFacts"])
                provider, route, model_id = row["deployment"]
                if provider == "openrouter" and model_id == "particle-ai/particle-1:free":
                    expected.add("access")
                if provider == "fireworks-ai" and model_id == "accounts/fireworks/models/muse-spark-open":
                    expected.add("access")
                if provider == "subq":
                    expected.add("outputBudget")
                if ((provider == "anthropic" and model_id in {
                        "claude-fable-5", "claude-fable-5-1", "claude-fable-5-2", "claude-opus-5-6"})
                        or (provider == "amazon-bedrock" and route == "messages" and model_id in {
                            "us.anthropic.claude-fable-5-2", "us.anthropic.claude-opus-5-6"})):
                    expected.add("access")
                if ((provider == "amazon-bedrock" and model_id in {
                        "us.moonshotai.kimi-k3", "us.zai.glm-5.3", "us.zai.glm-5.4",
                        "mistral.devstral-2-123b", "qwen.qwen3-coder-480b-a35b-v1:0"})
                        or (provider == "alibaba" and model_id == "qwen4-35b-a3b")):
                    expected.add("access")
                if (provider == "amazon-bedrock" and route == "responses"
                        and not model_id.endswith(("6.1-sol", "6.2-sol"))):
                    expected.add("structuredOutput")
                self.assertEqual(set(row.get("requestGuidance", {})), expected)
            self.assertEqual("toolClaim" in row, "toolCalling" not in row["missingFacts"])
            if "output_bound" in row["limits"]:
                self.assertNotIn("publishedMaximumOutput", row["missingFacts"])
                self.assertIn("exactMaximumOutput", row["missingFacts"])
            if "default_visible_output_tokens" in row["limits"]:
                self.assertIn("publishedMaximumOutput", row["missingFacts"])
                self.assertIn("exactMaximumOutput", row["missingFacts"])
        self.assertEqual(report["summary"]["rates"]["normalized_candidate_only"], 27)
        self.assertIn("setup_mismatch", report["holds"])
        bundle = snapshot(ROOT / "curation")["bundle"]
        self.assertNotIn("unverified", json.dumps(bundle).lower())
        current = bundle["prices"]
        previous = self.current["bundle"]["prices"]
        withdrawn = {("deepinfra", "default", "deepseek-ai/DeepSeek-V4.1-Flash"),
                     ("deepinfra", "default", "Qwen/Qwen3.8-27B")}
        self.assertEqual(current, [p for p in previous if deployment(p) not in withdrawn])
        self.assertTrue(reviewed_prices(previous, current, update))
        self.assertFalse(reviewed_prices(previous, current, {}))
        self.assertFalse(reviewed_prices(previous, previous, update))
        self.assertFalse(reviewed_prices(previous, current[1:], update))
        self.assertFalse(reviewed_prices(previous, current + current[:1], update))
        mutated = copy.deepcopy(current)
        mutated[0]["rates"] = {}
        self.assertFalse(reviewed_prices(previous, mutated, update))
        output = self.folder / "held.json"
        with self.assertRaisesRegex(CatalogError, "Resolve all selection"):
            run(ROOT / "curation", pins, metadata=output, sequence=recorded_sequence(ROOT / "releases/stable") + 1)
        self.assertFalse(output.exists())

    def test_pinned_editorial_changes_cannot_change_runtime_fields_or_drop_sources(self):
        update = json.loads((REVIEW / "pins.json").read_bytes())["browserUpdate"]
        baseline = index(self.current["inventory"])
        candidate = snapshot(ROOT / "curation")
        current = index(candidate["inventory"])
        selected = index(self.current["selection"])
        groups = ("draftClaims", "quoteUpdates", "priceNoteUpdates", "removals", "withdrawnPriceCandidates")
        for key in sorted({tuple(k) for name in groups for k in update[name]}):
            # A routed offer may have both a new quote and new metadata.
            approval = {name: [list(key)] for name in groups if list(key) in update[name]}
            before = {key: {"selected": key in selected, "evidence": baseline[key]}}
            after = {key: {"selected": "removals" not in approval and key in selected, "evidence": current[key]}}
            for row, source in ((before[key], self.current), (after[key], candidate)):
                row["tariff"] = [p for p in source["bundle"]["prices"] if deployment(p) == key]
            if list(key) in update["metadataUpdates"]:
                approval.update(metadataUpdates=[list(key)], metadataDeltaSha256=digest(affected(before, after)))
            self.assertTrue(reviewed_existing_rows(before, after, approval), key)
            self.assertFalse(reviewed_existing_rows(before, after, {}))
            self.assertFalse(reviewed_existing_rows(before, {}, approval))
            changed = copy.deepcopy(after)
            changed[key]["evidence"]["limits"]["context_tokens"] = 1
            self.assertFalse(reviewed_existing_rows(before, changed, approval))
            changed = copy.deepcopy(after)
            changed[key]["evidence"]["capabilities"]["tools"] = not current[key]["capabilities"].get("tools")
            self.assertFalse(reviewed_existing_rows(before, changed, approval))

    def test_note_only_tariff_edits_preserve_the_entire_original_quote(self):
        baseline = index(self.current["inventory"])
        update = json.loads((REVIEW / "pins.json").read_bytes())["browserUpdate"]
        wording = {
            "xiaomi": (" Xiaomi currently waives the cache write fee for a limited time. "
                       "Check the pay-as-you-go terms before budgeting for writes.", ""),
            "evren": ("Confirm credit settlement and spending approval with the account owner.",
                      "The inventory leaves account charge settlement and approval unverified."),
            "togetherai": ("The provider does not publish a separate cache-read rate for this ID.",
                           "Cache read remains unverified."),
        }
        for key in update["priceNoteUpdates"]:
            prior = baseline[tuple(key)]
            source = ROOT / "curation" / prior["sourceFile"]
            quotes = tomllib.loads(source.read_text())["price_observations"]
            current, original = wording[key[0]]
            self.assertNotEqual(digest(quotes), prior["observations"])
            for quote in quotes:
                if "notes" in quote:
                    quote["notes"] = [note.replace(current, original) for note in quote["notes"]]
            self.assertEqual(digest(quotes), prior["observations"], key)

    def test_metadata_review_pins_exact_additions_and_rejects_unrelated_changes(self):
        key = ("example", "default", "test")
        old = {"capabilities": {}, "cache": {"mode": "unverified"}, "evidence": {"prior": "digest"}}
        new = {"capabilities": {"prompt_cache": True}, "cache": {"mode": "automatic", "evidence_ref": "new"},
               "evidence": {"prior": "digest", "new": "hash"}}
        before = {key: {"selected": True, "evidence": old}}
        after = {key: {"selected": True, "evidence": new}}
        approval = {"metadataUpdates": [list(key)], "metadataDeltaSha256": digest(affected(before, after))}
        self.assertTrue(reviewed_existing_rows(before, after, approval))
        new["evidence"]["new"] = "changed"
        self.assertFalse(reviewed_existing_rows(before, after, approval))
        for bad in ({"capabilities": {"tools": True}}, {"evidence": {"new": "hash"}}, {"protocol": "other"}):
            changed = {key: {"selected": True, "evidence": {**new, **bad}}}
            approval["metadataDeltaSha256"] = digest(affected(before, changed))
            self.assertFalse(reviewed_existing_rows(before, changed, approval))

    def test_exact_review_cut_and_held_changes(self):
        report = self.report()
        self.assertEqual(report["unreviewed"], [])
        self.assertEqual(report["browserOnlyAdditions"], [
            ["openrouter", "default", "juice/juice-1"],
            ["openrouter", "default", "qwen/qwen3.8-flash-next"],
        ])
        self.assertEqual([item["deployment"] for item in report["changes"]], report["browserOnlyAdditions"])
        self.assertIn("browser_only_additions", report["holds"])
        self.assertIn("setup_mismatch", report["holds"])
        self.assertEqual(report["revisions"]["projection"], self.pins["browserUpdate"]["projectionSha256"])
        self.assertEqual(report["connectionChanges"], {"draft": [], "setup": []})
        self.assertEqual(self.current["bundle"]["prices"], self.baseline["bundle"]["prices"])
        self.assertEqual(report["seed"]["status"], "absent")
        self.assertEqual(report["promotion"], "held")
        summary = report["summary"]
        self.assertEqual([summary[key] for key in ("draft", "selected", "pages", "setup", "excluded")],
                         [176, 138, 136, 136, 38])
        self.assertEqual([summary[key] for key in ("reviewedTools", "candidateTools", "heldDeclarations",
                                                 "exactToolProofs")], [106, 106, 0, 4])
        self.assertEqual(summary["rates"]["normalized_candidate_only"], 31)
        self.assertEqual(sum(summary["rates"].values()), 138)
        self.assertEqual(report["qualification"]["browser_only"],
                         {"deployments": 2, "rateCandidates": 0, "streamRecords": 0, "toolProofs": 0})
        self.assertEqual(report["qualification"]["packaged"],
                         {"deployments": 136, "rateCandidates": 31, "streamRecords": 5, "toolProofs": 4})
        self.assertEqual(report["qualification"]["source_only"]["deployments"], 38)
        self.assertEqual([row["deployment"] for row in report["coverage"] if row["distribution"] == "browser_only"],
                         report["browserOnlyAdditions"])
        self.assertEqual(sum(row["packagedToolClaim"] is True for row in report["coverage"]), 106)
        self.assertEqual(sum(bool(row["packagedToolProof"]) for row in report["coverage"]), 4)
        self.assertEqual(report["setupChanges"], report["changes"])
        self.assertEqual(self.reviews[0]["normalized"]["sha256"],
                         "f866a6e047d1e6dc0c6d16263d8fd70b513a942d7dea38ae92b2ec2533bb4c6d")
        self.assertEqual(report["build"]["normalized"]["sha256"], self.pins["browserUpdate"]["normalizedSha256"])

    def test_the_shipped_native_floor_is_larger_than_the_selection(self):
        report = self.report()
        self.assertIn("native_floor", report["holds"])
        floor = report["nativeFloor"]
        self.assertEqual(floor["coverage"], {"absent": 55, "named_only": 12, "default": 17})
        self.assertEqual(len(floor["rows"]), 84)
        starters = {row["deployment"][0]: row for row in floor["rows"] if row["starter"]}
        self.assertEqual(set(starters), {"anthropic", "gemini", "openai", "deepseek"})
        self.assertIn("limits", starters["anthropic"]["holds"])
        self.assertIn("missing_rates", starters["gemini"]["holds"])
        self.assertIn("reasoning", starters["deepseek"]["holds"])
        self.assertEqual(starters["openai"]["deployment"], ["openai", "default", "gpt-5.4-mini"])
        self.assertEqual(starters["openai"]["holds"], ["named_only"])
        alternative, = starters["openai"]["alternatives"]
        self.assertEqual(alternative["route"], "responses")
        self.assertEqual(alternative["protocol"], "openai-responses")
        carbon = next(row for row in floor["rows"] if row["deployment"][2] == "gemini-4-carbon")
        self.assertIn("limits", carbon["holds"])
        self.assertIn("rate_difference", carbon["holds"])
        self.assertEqual(carbon["snapshotRates"]["input_tokens"], 200_000_000)
        self.assertEqual(carbon["candidateRates"]["input_tokens"], 400_000_000)
        self.assertIn({"field": "limits.max_output_tokens", "before": 32768, "after": 65536},
                      carbon["changes"])

    def test_native_floor_requires_the_exact_recipient_and_all_meters(self):
        current = copy.deepcopy(self.current)
        gemini = next(row for row in current["bundle"]["providers"] if row["id"] == "gemini")
        gemini["base_url"] += "/changed"
        price = next(row for row in current["bundle"]["prices"] if row["model"] == "gemini-4-neon")
        price["rates"] = [rate for rate in price["rates"] if rate["meter"] != "cache_read_tokens"]
        report = self.report(current)
        changed = next(row for row in report["nativeFloor"]["rows"] if row["deployment"][2] == price["model"])
        self.assertEqual(changed["holds"], ["recipient", "rate_difference"])
        self.assertEqual(changed["changes"][0]["field"], "recipient.base_url")
        self.assertNotIn("cache_read_tokens", changed["candidateRates"])
        self.assertIn("cache_read_tokens", changed["snapshotRates"])

    def test_native_prices_compare_exact_integer_amounts_only_on_simple_token_schedules(self):
        rate = {"meter": "input_tokens", "quantityUnit": "tokens", "per": 1_000_000, "amount": "0.00000001"}
        price = {"unit": "USD", "scale": 8, "rates": [rate]}
        self.assertEqual(flat_rates([price]), ({"input_tokens": 1}, None))
        for prices, reason in [
            ([], "missing_rates"),
            ([price, price], "schedule_review"),
            ([{**price, "effectiveUntil": "2026-12-10T00:00:00Z"}], "schedule_review"),
            ([{**price, "contextTiers": [{}]}], "schedule_review"),
            ([{**price, "unit": "credits"}], "unit_review"),
            ([{**price, "scale": 9}], "unit_review"),
            ([{**price, "rates": [rate, rate]}], "meter_review"),
            ([{**price, "rates": [{**rate, "per": 1}]}], "meter_review"),
            ([{**price, "rates": [{**rate, "quantityUnit": "images"}]}], "meter_review"),
            ([{**price, "rates": [{**rate, "amount": "0.000000001"}]}], "precision_review"),
        ]:
            with self.subTest(prices=prices):
                self.assertEqual(flat_rates(prices), (None, reason))

    def test_native_default_surfaces_denials_and_time_rules_accepted_by_the_wire_reader(self):
        current = copy.deepcopy(self.current)
        bundle = current["bundle"]
        gemini = next(row for row in bundle["providers"] if row["id"] == "gemini")
        target = next(row for row in gemini["models"] if row["id"] == "gemini-4-neon")
        restrictions = {"tools": False, "reasoning": False, "structured_output": False,
                        "vision": False, "streaming": False}
        target["capabilities"].update(restrictions)
        price = next(row for row in bundle["prices"] if row["model"] == target["id"])
        price["timeRules"] = [{"weekdaysUtc": [1], "startUtc": "01:00", "endUtc": "02:00",
                               "meters": ["input_tokens"], "multiplier": "3", "evidenceRef": price["evidenceRef"]}]
        review, = review_bundles(self.folder, self.command, [bundle])
        report = self.report(current, [self.reviews[0], review, review, self.reviews[3]])
        item = next(row for row in report["nativeFloor"]["rows"] if row["deployment"][2] == target["id"])
        self.assertEqual(item["holds"], ["request_controls_review", "schedule_review"])
        self.assertIsNone(item["candidateRates"])
        self.assertEqual(item["changes"], [
            {"field": "capabilities." + name, "before": None if name == "streaming" else True, "after": False}
            for name in sorted(restrictions)
        ])

    def test_native_profile_follows_the_readers_resolved_settings(self):
        def flash(report):
            return next(row for row in report["nativeFloor"]["rows"]
                        if row["deployment"] == ["deepseek", "default", "deepseek-flash"])

        original = flash(self.report())
        self.assertIn("profile_review", original["holds"])
        self.assertIn({"field": "profile.compat.usage_layout", "before": "deepseek", "after": "openai"},
                      original["changes"])
        current = copy.deepcopy(self.current)
        bundle = current["bundle"]
        provider = next(row for row in bundle["providers"] if row["id"] == "deepseek")
        provider["preset"] = "deepseek-chat-v1"
        provider["compat"] = {"stream_usage": "include_usage"}
        review, = review_bundles(self.folder, self.command, [bundle])
        exact = flash(self.report(current, [self.reviews[0], review, review, self.reviews[3]]))
        self.assertNotIn("profile_review", exact["holds"])
        self.assertIn("reasoning", exact["holds"])
        self.assertIn("missing_rates", exact["holds"])

    def test_openai_default_cannot_silently_inherit_generic_chat_settings(self):
        bundle = copy.deepcopy(self.current["bundle"])
        provider = next(row for row in bundle["providers"] if row["id"] == "openai")
        model = next(row for row in provider["models"] if row["id"] == "gpt-5.4-mini")
        del model["route"]
        price = next(row for row in bundle["prices"] if row["provider"] == "openai" and row["model"] == model["id"])
        price["route"] = "default"
        for evidence in bundle["evidence"]:
            if evidence["appliesTo"] == "openai/responses/gpt-5.4-mini":
                evidence["appliesTo"] = "openai/default/gpt-5.4-mini"
        official = copy.deepcopy(bundle)
        next(row for row in official["providers"] if row["id"] == "openai")["preset"] = "openai-official-chat-v1"
        reviews = review_bundles(self.folder, self.command, [bundle, official])
        providers, models = native_inventory(self.pins)
        key = ("openai", "default", model["id"])
        for candidate, review, expected in zip([bundle, official], reviews, [["profile_review"], []], strict=True):
            selected = deployments(candidate, review["profiles"])[key]
            selected.update(tariff=[price], evidence={"priceCandidate": "normalized_candidate_only"})
            floor = compare_native(providers, models, {key: selected}, field_changes)
            item = next(row for row in floor["rows"] if row["deployment"] == list(key))
            self.assertEqual(item["holds"], expected)
            if expected:
                self.assertIn({"field": "profile.compat.output_field", "before": "max_completion_tokens",
                               "after": "max_tokens"}, item["changes"])

    def test_native_reasoning_distinguishes_absence_and_an_empty_descriptor(self):
        for snapshot, supported in [({}, False), ({"reasoning": {}}, True)]:
            self.assertEqual(control_changes(snapshot, {"capabilities": {"reasoning": supported}}), [])
            self.assertEqual(control_changes(snapshot, {"capabilities": {"reasoning": not supported}}),
                             [{"field": "capabilities.reasoning", "before": supported, "after": not supported}])
            self.assertEqual(control_changes(snapshot, {}), [])

    def test_native_inventory_rejects_changed_exports_and_missing_starters(self):
        with self.assertRaises(CatalogError):
            native_inventory({**self.pins, "nativeSha256": "0" * 64})
        providers, models = native_inventory(self.pins)
        del models["openai", "default", providers["openai"]["starterModel"]]
        with self.assertRaisesRegex(CatalogError, "Every starter"):
            compare_native(providers, models, {}, field_changes)

    def test_astra_routes_keep_route_limits_and_price_boundaries(self):
        inventory = index(self.current["inventory"])
        astra = [key for key in index(self.current["selection"]) if key[2].endswith("gpt-6.3-astra")]
        self.assertEqual(len(astra), 4)
        for deployment in astra:
            with self.subTest(deployment=deployment):
                provider, route, model = deployment
                row = inventory[provider, route, model]
                self.assertEqual(row["limits"]["context_tokens"], 1_050_000)
                self.assertEqual(row["limits"]["max_output_tokens"], 130_000 if provider == "amazon-bedrock" else 128_000)
                self.assertEqual(row["capabilities"]["audio_input"], provider != "amazon-bedrock")
                self.assertEqual(row["textStreamQualification"], "missing")
                routed = provider == "openrouter"
                self.assertEqual(row["priceCandidate"], "observation_only" if routed else "unqualified_billing_condition")
                source = tomllib.loads((ROOT / "curation" / row["sourceFile"]).read_text())
                short, long = source["price_observations"]
                self.assertEqual(short["max_input_tokens"], 272_000)
                self.assertEqual(long["min_input_tokens"], 272_001)
                self.assertEqual(short["scope"], long["scope"])
                for tier in (short, long):
                    self.assertEqual(tier["route"], route)
                    self.assertEqual(tier.get("observation_only", False), routed)

    def test_release_requires_exact_source_profiles_and_directory(self):
        for field in ("observations", "policy", "profile", "directory", "features"):
            with self.subTest(field=field):
                current = copy.deepcopy(self.current)
                reviews = copy.deepcopy(self.reviews)
                client = copy.deepcopy(self.client)
                pins = copy.deepcopy(self.pins)
                if field == "observations":
                    index(current["inventory"])["openai", "responses", "gpt-6.3-astra"]["observations"] = "0" * 64
                elif field == "policy":
                    current["policy"] = "0" * 64
                elif field == "profile":
                    for review in reviews[1:3]:
                        index(review["profiles"])["openai", "responses", "gpt-6.3-astra"]["preset"] = "changed"
                elif field == "directory":
                    next(row for row in client["directory"] if row["id"] == "openai")["modelCount"] += 1
                else:
                    index(client["setup"]["features"])["evren", "default", "glm-5.3"]["toggle"] = 1
                report = compare(self.baseline, current, client, self.pages, self.public, reviews, pins)
                self.assertTrue(report["unreviewed"])
                self.assertIn("unreviewed_changes", report["holds"])
                self.assertEqual(report["browserOnlyAdditions"], self.pins["browserUpdate"]["additions"])

    def test_seed_matches_the_selection_and_rejects_held_models_and_evidence(self):
        selected = index(self.current["selection"])
        bundle = self.current["bundle"]
        profiles = self.reviews[1]["profiles"]
        seed = {"verifiedAt": "2026-12-13T00:00:00Z", "bundle": bundle, "profiles": profiles,
                "identity": {"channel": "stable"}, "descriptor": {}, "revocations": []}

        def diff():
            return compare_seed(seed, self.current, profiles, self.native)

        self.assertEqual(len(diff()["changes"]), 38)
        seed["profiles"] = [v for k, v in index(profiles).items() if k in selected]
        providers = copy.deepcopy(self.client["setup"]["providers"])
        for provider in providers:
            draft = next(row for row in bundle["providers"] if row["id"] == provider["id"])
            provider["models"] = [model for model in draft["models"]
                                  if (provider["id"], model.get("route", "default"), model["id"]) in selected]
        seed["bundle"] = {**bundle, "providers": providers}
        self.assertIn("seed_mismatch", evaluate_readiness({**self.report(), "seed": diff()})["holds"])
        seed["bundle"]["evidence"] = [row for row in bundle["evidence"]
                                      if tuple(row["appliesTo"].split("/", 2)) in selected]
        self.assertNotIn("seed_mismatch", evaluate_readiness({**self.report(), "seed": diff()})["holds"])

    def test_removed_selection_preserves_source_and_packaged_proof(self):
        current = copy.deepcopy(self.current)
        key = ("evren", "default", "deepseek-v4.1-flash")
        current["selection"].remove(index(current["selection"])[key])
        report = self.report(current)
        self.assertEqual(report["removedFromSource"], [])
        removed, = [row for row in report["coverage"] if row["distribution"] == "removed_from_selection"]
        self.assertEqual(removed["deployment"], list(key))
        self.assertTrue(removed["packagedToolProof"])
        self.assertIn("Requalify changed exact tool proofs.", report["unreviewed"])
        self.assertEqual(report["qualification"]["removed_from_selection"]["toolProofs"], 1)
        self.assertEqual(report["qualification"]["packaged"]["deployments"], 135)

    def test_removed_source_retains_packaged_proof(self):
        current = copy.deepcopy(self.current)
        key = ("evren", "default", "deepseek-v4.1-flash")
        for section in ("selection", "inventory"):
            current[section].remove(index(current[section])[key])
        bundle = current["bundle"]
        provider = next(row for row in bundle["providers"] if row["id"] == key[0])
        provider["models"] = [row for row in provider["models"] if row["id"] != key[2]]
        bundle["prices"] = [row for row in bundle["prices"] if row["model"] != key[2] or row["provider"] != key[0]]
        bundle["evidence"] = [row for row in bundle["evidence"] if row["appliesTo"] != "/".join(key)]
        review = review_bundles(self.folder, self.command, [bundle])[0]
        report = self.report(current, [self.reviews[0], review, review, self.reviews[3]])
        self.assertIn("setup_mismatch", report["holds"])
        removed, = report["removedFromSource"]
        self.assertEqual(removed["deployment"], list(key))
        self.assertTrue(removed["packagedToolClaim"])
        self.assertTrue(removed["packagedToolProof"])
        self.assertIn("Requalify changed exact tool proofs.", report["unreviewed"])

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
        self.assertEqual(report["changes"], self.report()["changes"])
        for scope in ("draft", "setup"):
            self.assertIn("openai.routes.default.base_url", [row["field"] for row in report["connectionChanges"][scope]])
        seed = {"verifiedAt": "2026-12-13T00:00:00Z", "bundle": self.current["bundle"], "profiles": self.reviews[1]["profiles"],
                "identity": {}, "descriptor": {}, "revocations": []}
        diff = compare_seed(seed, changed, self.reviews[1]["profiles"], self.native)
        self.assertEqual(diff["connectionChanges"][0]["field"], "openai.routes.default.base_url")
        plain = {"providers": [{"id": "discovery", "base_url": "https://example.org"}]}
        self.assertEqual(deployments(plain, []), {})

    def test_billing_applies_to_all_routes_in_setup_draft_and_verified_seed(self):
        changed = copy.deepcopy(self.current)
        provider = next(p for p in changed["bundle"]["providers"] if p["id"] == "evren")
        provider["billing"] = {"class": "metered", "unit": "USD"}
        review = review_bundles(self.folder, self.command, [changed["bundle"]])[0]
        original = self.reviews[1]["profiles"]
        seed = {"verifiedAt": "2026-12-13T00:00:00Z", "bundle": self.current["bundle"], "profiles": original,
                "identity": {}, "descriptor": {}, "revocations": []}
        seed_diff = compare_seed(seed, changed, review["profiles"], self.native)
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
        display = compare_seed(seed, changed, original, self.native)["changes"]
        self.assertEqual(sum(row["changes"][0]["field"] == "deployment" for row in display), 38)
        display = [item for item in display if item["deployment"][0] == "evren"]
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
        comparison = compare_seed(seed, self.current, self.reviews[1]["profiles"], self.native)
        self.assertEqual(comparison["verifiedAt"], "2026-12-06T12:00:00.000Z")
        self.assertEqual(comparison["identity"]["manifestSha256"],
                         "3ed719646e8bb5fdc9d5a7b9d1735af12ea966be64a4763fa6329d9006ebcd4a")
        self.assertTrue(comparison["changes"])
        self.assertIn("seed_channel", evaluate_readiness({**self.report(), "seed": comparison})["holds"])
        wrong = subprocess.run([*command, FIXTURES / "signed-v1/roots.json", "0.2.0"], capture_output=True)
        self.assertNotEqual(wrong.returncode, 0)
        self.assertEqual(wrong.stdout, b"")

    def test_withdrawals_are_scoped_to_selected_deployments_even_with_slashes(self):
        profiles = self.reviews[1]["profiles"]
        snapshot = {**self.current, "selection": [
            {"provider": "openrouter", "route": "default", "model": "openai/gpt-6.3-astra"},
            {"provider": "openai", "route": "responses", "model": "gpt-6.3-astra"},
        ]}
        seed = {"verifiedAt": "2026-12-13T00:00:00Z", "bundle": self.current["bundle"], "profiles": profiles,
                "identity": {"channel": "stable"}, "descriptor": {}, "revocations": [
                    {"kind": "model", "id": "openrouter/default/OpenAI/gpt-6.3-astra"},
                    {"kind": "model", "id": "openrouter/default/openai"},
                    {"kind": "route", "id": "openai/default"},
                    {"kind": "model", "id": "openai/default/gpt-6.3-astra"},
                    {"kind": "provider", "id": "amazon-bedrock"},
                ]}
        defaults = compare_seed(seed, snapshot, profiles, self.native)
        self.assertEqual(defaults["affectedWithdrawals"], [])
        self.assertEqual(defaults["withdrawnDefaults"], [
            {"deployment": ["openai", "responses", "gpt-6.3-astra"], "scopes": ["route", "model"]},
        ])
        seed["revocations"].extend([{"kind": "model", "id": "openrouter/default/openai/gpt-6.3-astra"},
                                    {"kind": "provider", "id": "openai"},
                                    {"kind": "route", "id": "openai/responses"}])
        comparison = compare_seed(seed, snapshot, profiles, self.native)
        self.assertEqual(len(comparison["changes"]), len(profiles) - len(snapshot["selection"]))
        self.assertTrue(all(tuple(row["deployment"]) not in index(snapshot["selection"])
                            for row in comparison["changes"]))
        self.assertEqual(comparison["affectedWithdrawals"], [
            {"deployment": ["openai", "responses", "gpt-6.3-astra"], "scopes": ["provider", "route"]},
            {"deployment": ["openrouter", "default", "openai/gpt-6.3-astra"], "scopes": ["model"]},
        ])

    def test_custom_named_route_depends_on_default_setup_but_not_default_model(self):
        profiles = self.reviews[1]["profiles"]
        model = "global.openai.gpt-6.3-astra"
        snapshot = {**self.current, "selection": [
            {"provider": "amazon-bedrock", "route": "responses", "model": model},
        ]}
        seed = {"verifiedAt": "2026-12-13T00:00:00Z", "bundle": self.current["bundle"], "profiles": profiles,
                "identity": {"channel": "stable"}, "descriptor": {},
                "revocations": [{"kind": "model", "id": "amazon-bedrock/default/" + model}]}
        self.assertEqual(compare_seed(seed, snapshot, profiles, self.native)["withdrawnDefaults"], [])
        seed["revocations"].append({"kind": "route", "id": "amazon-bedrock/default"})
        self.assertEqual(compare_seed(seed, snapshot, profiles, self.native)["withdrawnDefaults"], [
            {"deployment": ["amazon-bedrock", "responses", model], "scopes": ["route"]},
        ])

    def test_seed_checks_unlisted_native_withdrawals_and_the_verification_clock(self):
        bundle = copy.deepcopy(self.current["bundle"])
        profiles = self.reviews[1]["profiles"]
        seed = {"bundle": bundle, "profiles": profiles, "identity": {"channel": "stable"}, "descriptor": {},
                "revocations": [{"kind": "model", "id": "anthropic/default/claude-haiku-4-5"}]}
        price = next(row for row in bundle["prices"] if row["model"] == "gemini-4-neon")
        price.update(effectiveFrom="2026-12-10T00:00:00Z", effectiveUntil="2026-12-11T00:00:00Z")
        for time, gap in [("2026-12-09T23:59:59.999Z", True), ("2026-12-10T00:00:00Z", False),
                          ("2026-12-10T23:59:59.999Z", False), ("2026-12-11T00:00:00Z", True)]:
            with self.subTest(time=time):
                diff = compare_seed({**seed, "verifiedAt": time}, self.current, profiles, self.native)
                self.assertEqual(diff["affectedWithdrawals"], [])
                self.assertEqual(diff["nativeWithdrawals"], [
                    {"deployment": ["anthropic", "default", "claude-haiku-4-5"], "scopes": ["model"]},
                ])
                self.assertEqual(diff["nativeRateGaps"], [["gemini", "default", "gemini-4-neon"]] if gap else [])

    def test_readiness_depends_on_all_review_observations(self):
        seed = {"status": "verified_exchange", "changes": [], "connectionChanges": [],
                "identity": {"channel": "stable"}, "affectedWithdrawals": [], "withdrawnDefaults": [],
                "nativeWithdrawals": [], "nativeRateGaps": []}
        ready = {"unreviewed": [], "setupChanges": [], "connectionChanges": {"setup": []},
                 "nativeFloor": {"rows": [{}], "holds": {}},
                 "summary": {"selected": 1, "rates": {"normalized_candidate_only": 1},
                             "exactTextStreams": 1, "candidateTools": 1, "exactToolProofs": 1},
                 "seed": seed}
        self.assertEqual(evaluate_readiness(ready)["promotion"], "ready_for_review")
        for change, reason in [
            ({"unreviewed": ["different limits"]}, "unreviewed_changes"),
            ({"nativeFloor": {"rows": [], "holds": {}}}, "native_floor"),
            ({"nativeFloor": {"rows": [{}], "holds": {"absent": 1}}}, "native_floor"),
            ({"seed": {**seed, "nativeWithdrawals": ["one"]}}, "seed_native_withdrawals"),
            ({"seed": {**seed, "nativeRateGaps": ["one"]}}, "seed_native_rate_gap"),
            ({"browserOnlyAdditions": [["provider", "default", "draft"]]}, "browser_only_additions"),
            ({"setupChanges": ["tools"]}, "setup_mismatch"),
            ({"connectionChanges": {"setup": ["billing"]}}, "setup_connection_mismatch"),
            ({"seed": {"status": "absent"}}, "missing_verified_seed"),
            ({"seed": {**seed, "changes": ["rate"]}}, "seed_mismatch"),
            ({"seed": {**seed, "identity": {"channel": "staging"}}}, "seed_channel"),
            ({"seed": {**seed, "affectedWithdrawals": ["one"]}}, "seed_withdrawals"),
            ({"seed": {**seed, "withdrawnDefaults": ["one"]}}, "seed_default_withdrawals"),
            ({"summary": {**ready["summary"], "exactTextStreams": 0}}, "stream_coverage"),
            ({"summary": {**ready["summary"], "exactToolProofs": 0}}, "tool_coverage"),
            ({"summary": {**ready["summary"], "selected": 0, "rates": {}, "exactTextStreams": 0}}, "price_coverage"),
        ]:
            result = evaluate_readiness({**ready, **change})
            self.assertEqual(result["holds"], [reason])
            self.assertEqual(result["promotion"], "held")

    def test_sequence_includes_unfinished_slots_and_orders_numerically(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)
            with self.assertRaisesRegex(CatalogError, "Missing stable"):
                recorded_sequence(path)
            for name in ("1-3", "1-10", "1-9"):
                (path / name).mkdir()
            self.assertEqual(recorded_sequence(path), 10)

    def test_readiness_gate_keeps_known_holds_out_of_promotion(self):
        result = subprocess.run([sys.executable, "-B", ROOT / "scripts/compare_catalog.py", ROOT / "curation",
                                 "--require-ready", "--metadata", self.folder / "held.json",
                                 "--sequence", "4"], capture_output=True)
        self.assertFalse((self.folder / "held.json").exists())
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(b"offline floor", result.stderr)
        self.assertEqual(json.loads(result.stdout)["promotion"], "held")
