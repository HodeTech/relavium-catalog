import hashlib
import json
from datetime import date, timedelta
from pathlib import Path
import re
import shutil
import tempfile
import tomllib
import unittest

from build_catalog_site import ASSETS, BRAND_MARKS_DECLARATION, ROOT, allowed_documentation, build, price_for_browser, project_source, read_mark
from catalog_prices import CatalogError, audit


def browser_assets(output):
    [root] = (output / "assets").iterdir()
    return root


class CatalogSiteTests(unittest.TestCase):
    def test_luna_and_routed_controls_keep_their_own_sources(self):
        data = project_source(ROOT / "curation")
        rows = {(row["provider"], row["id"]): row for row in data["models"]}
        luna = rows["openrouter", "openai/gpt-6-luna"]
        self.assertEqual(luna["limits"], {"context_tokens": "1050000", "max_output_tokens": "128000"})
        self.assertEqual(luna["cache"]["mode"], "automatic_and_explicit")
        self.assertEqual(luna["cache"]["minPromptTokens"], 1024)
        self.assertEqual(luna["cache"]["explicitTtlSeconds"], [1800, 43200])
        self.assertEqual(luna["cache"]["defaultExplicitTtlSeconds"], 1800)
        self.assertEqual(rows["amazon-bedrock", "us.openai.gpt-6-luna"]["cache"]["explicitTtlSeconds"], [1800])
        self.assertEqual(data["sources"][luna["cache"]["sourceRef"]]["sourceUrl"],
                         "https://openrouter.ai/docs/guides/best-practices/prompt-caching")
        controls = luna["reasoning"]
        self.assertEqual(controls["effortValues"], ["max", "xhigh", "high", "medium", "low", "none"])
        self.assertFalse(controls["mandatory"])
        self.assertTrue(controls["defaultEnabled"])
        self.assertEqual(controls["defaultEffort"], "medium")
        self.assertEqual(data["sources"][controls["sourceRef"]]["sourceUrl"],
                         "https://openrouter.ai/api/v1/model/openai/gpt-6-luna")
        qwen = rows["openrouter", "qwen/qwen3.8-flash"]["reasoning"]
        self.assertEqual(qwen["status"], "no_effort_control")
        self.assertNotIn("effortValues", qwen)
        self.assertTrue(qwen["supportsTokenBudget"])
        deepseek = "deepseek-ai/DeepSeek-V4.1-Flash-1214"
        self.assertEqual(rows["deepinfra", deepseek]["reasoning"]["effortAliases"],
                         {"medium": "high", "xhigh": "max"})
        self.assertEqual(rows["togetherai", deepseek]["reasoning"]["effortRange"], {"min": "1", "max": "100"})
        self.assertNotIn("effortRange", rows["deepinfra", deepseek]["reasoning"])
        self.assertNotIn("reasoning", rows["togetherai", deepseek + "-spot"])

    def test_public_documentation_matches_exact_reviewed_hosts_without_queries(self):
        policy = {"documentation": ["docs.example.com"], "documentation_pages": ["https://example.com/model"]}
        self.assertTrue(allowed_documentation("https://docs.example.com/pricing#reserved", policy))
        self.assertTrue(allowed_documentation("https://example.com/model", policy))
        self.assertFalse(allowed_documentation("https://example.com/model/other", policy))
        for url in ("https://example.com/pricing", "https://docs.example.com/pricing?account=1",
                    "http://docs.example.com/pricing", "https://docs.example.com:8443/pricing"):
            self.assertFalse(allowed_documentation(url, policy))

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
            assets = browser_assets(first)
            self.assertRegex(assets.name, re.compile(r"^[0-9a-f]{24}$"))
            expected = {Path("index.html"), Path("404.html"), *(Path("assets", assets.name, name)
                        for name in (*ASSETS, "catalog.json"))}
            self.assertEqual({p.relative_to(first) for p in first.rglob("*") if p.is_file()}, expected)
            index = (first / "index.html").read_text()
            self.assertIn(f"./assets/{assets.name}/app.js", index)
            self.assertIn(f' href="./assets/{assets.name}/favicon.png"', index)
            self.assertIn(f' href="./assets/{assets.name}/apple-touch-icon.png"', index)
            self.assertIn(f' src="./assets/{assets.name}/catalog-mark.png"', index)
            self.assertIn(f' src="./assets/{assets.name}/catalog-station.jpg"', index)
            self.assertIn("font-src 'self'", index)
            not_found = (first / "404.html").read_text()
            self.assertIn(f' src="/catalog/assets/{assets.name}/catalog-lost-trail.jpg"', not_found)
            self.assertIn(f' href="/catalog/assets/{assets.name}/styles.css"', not_found)
            self.assertIn(' href="/catalog/"', not_found)
            self.assertIn(' href="https://relavium.ai/"', not_found)
            for name in ("favicon.png", "catalog-mark.png", "apple-touch-icon.png", "catalog-station.jpg", "catalog-lost-trail.jpg",
                         "dm-sans.woff2", "fraunces.woff2", "dm-sans-license.txt", "fraunces-license.txt"):
                self.assertEqual((assets / name).read_bytes(), (ROOT / ASSETS[name]).read_bytes())
            for name in expected:
                self.assertEqual((first / name).read_bytes(), (second / name).read_bytes())
            self.assertEqual(demo["mode"], "demo")
            self.assertIn(BRAND_MARKS_DECLARATION, (assets / "app.js").read_bytes())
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
            data = json.loads((browser_assets(output) / "catalog.json").read_text(encoding="utf-8"))
            self.assertEqual(data["mode"], "draft")
            self.assertNotIn("unverified", json.dumps(data).lower())
            for path in (source / "models").glob("*/*.toml"):
                self.assertNotIn("unverified", path.read_text(encoding="utf-8").lower(), path)
            self.assertEqual(len(data["providers"]), summary["providers"])
            self.assertEqual(len(data["models"]), summary["models"])
            self.assertEqual(sum(len(model["prices"]) for model in data["models"]), summary["observations"])
            historical = [price for model in data["models"] for price in model["prices"] if "superseded_by" in price]
            self.assertEqual(len(historical), 92)
            routed = {row["id"]: row for row in data["models"] if row["provider"] == "openrouter"}
            for model, limit in [("moonshotai/kimi-k3.1-pro", "943718"),
                                 ("nvidia/nemotron-3.5-lightning", "235929")]:
                self.assertEqual(routed[model]["limits"]["max_output_tokens"], limit)
            self.assertEqual(routed["moonshotai/kimi-k3.1-pro"]["routing"]["activeEndpoints"], 45)
            mimo = routed["xiaomi/mimo-v2.6-flash"]
            self.assertEqual(mimo["routing"]["parallelToolEndpoints"], 1)
            self.assertTrue(mimo["capabilities"]["parallelTools"])
            self.assertEqual(routed["deepseek/deepseek-v4-pro"]["limits"]["max_output_tokens"], "943718")
            self.assertEqual(routed["minimax/minimax-m4"]["limits"]["max_output_tokens"], "524288")
            for model in data["models"]:
                if model["provider"] == "togetherai" and model["id"] in {"Qwen/Qwen4-Max", "Qwen/Qwen3.8-Flash"}:
                    self.assertEqual(model["lifecycle"]["retirementDate"], "2027-01-04")
                    self.assertIn("unavailable", model["requestGuidance"]["availability"]["note"])
            glm = next(row for row in data["models"] if row["id"] == "z-ai/glm-5.3-flash")
            latest, = [price for price in glm["prices"] if "superseded_by" not in price]
            self.assertEqual({rate["meter"]: rate["amount"] for rate in latest["rates"]},
                             {"input_tokens": "0.075", "output_tokens": "0.25", "cache_read_tokens": "0.015"})
            self.assertTrue(all(price["superseded_by"] in data["sources"] for price in historical))
            limit_refs = {ref for model in data["models"] for ref in model.get("limitSources", {}).values()}
            lifecycle_refs = {model["lifecycle"]["evidenceRef"] for model in data["models"] if model.get("lifecycle")}
            tool_refs = {model["toolCalling"]["sourceRef"] for model in data["models"]
                         if "sourceRef" in model.get("toolCalling", {})}
            feature_refs = {model[field]["sourceRef"] for model in data["models"]
                            for field in ("capabilities", "reasoning", "cache", "routing") if "sourceRef" in model.get(field, {})}
            feature_refs.update(ref for model in data["models"]
                                for ref in model.get("capabilities", {}).get("featureSources", {}).values())
            feature_refs.update(model["cache"]["exampleSourceRef"] for model in data["models"]
                                if "exampleSourceRef" in model.get("cache", {}))
            feature_refs.update(model["billingBasis"]["sourceRef"] for model in data["models"] if "billingBasis" in model)
            feature_refs.update(model["billingBasis"]["usageSourceRef"] for model in data["models"]
                                if "usageSourceRef" in model.get("billingBasis", {}))
            feature_refs.update(note["sourceRef"] for model in data["models"]
                                for note in model.get("requestGuidance", {}).values())
            self.assertEqual(set(data["sources"]), set(evidence) | limit_refs | lifecycle_refs | tool_refs | feature_refs)
            for provider in data["providers"]:
                self.assertEqual(set(provider), {"id", "name", "docs", "routes"})
                self.assertTrue(all(set(route) == {"id", "protocol"} for route in provider["routes"]))
            for model in data["models"]:
                for price in model["prices"]:
                    self.assertEqual(price["route"], model["route"])
                    self.assertIn(price["evidence_ref"], data["sources"])

    def test_archived_deployments_need_a_fresh_review_before_selection(self):
        source = ROOT / "curation"
        policy = tomllib.loads((source / "browser-publication.toml").read_text())
        policy["providers"]["fireworks-ai"]["excluded_models"].remove("accounts/fireworks/models/gpt-oss-120b")
        with self.assertRaisesRegex(CatalogError, "Recheck the unavailable deployment"):
            project_source(source, policy)

    def test_setup_labels_require_the_reviewed_bundle(self):
        source = ROOT / "curation"
        policy = tomllib.loads((source / "browser-publication.toml").read_text())
        policy["setup"]["bundle_sha256"] = "0" * 64
        with self.assertRaisesRegex(CatalogError, "Setup bundle differs"):
            project_source(source, policy)

    def test_announced_retirement_holds_a_new_review_without_breaking_older_builds(self):
        source = ROOT / "curation"
        policy = tomllib.loads((source / "browser-publication.toml").read_text())
        self.assertTrue(project_source(source, {**policy, "reviewed_on": "2027-01-29"})["models"])
        for day in ("2027-01-30", "2027-01-31", "2027-03-30", "2027-03-31"):
            with self.subTest(day=day), self.assertRaisesRegex(CatalogError, "announced retirement"):
                project_source(source, {**policy, "reviewed_on": day})

    def test_invalid_source_leaves_no_visible_or_partial_output(self):
        with tempfile.TemporaryDirectory() as parent:
            output = Path(parent) / "site"
            with self.assertRaises(CatalogError):
                build(output, Path(parent) / "invalid-source")
            self.assertEqual(list(Path(parent).iterdir()), [])

    def test_same_exact_model_on_two_routes_does_not_mix_browser_rates(self):
        with tempfile.TemporaryDirectory() as parent:
            source = Path(parent) / "source"
            shutil.copytree(ROOT / "test" / "fixtures" / "example-catalog", source)
            provider = source / "providers/example-ai.toml"
            provider.write_text(provider.read_text() + '\n[[routes]]\nid = "alt"\nprotocol = "openai-chat"\n')
            evidence = source / "evidence/example-model-v1.json"
            record = json.loads(evidence.read_text())
            record["metadataRoutes"] = ["default", "alt"]
            evidence.write_text(json.dumps(record))
            model = source / "models/example-ai/chat-v1.toml"
            model.write_text(model.read_text() + '\n[[price_observations]]\n'
                             'evidence_ref = "example-model-v1"\nroute = "default"\n'
                             'unit = "USD"\nscope = "Standard"\n'
                             'rates = [{ meter = "input_tokens", amount = "0.25", per = 1000000, quantity_unit = "tokens" }]\n')
            model.with_name("chat-v1-alt.toml").write_text(model.read_text().replace(
                'id = "example/chat-v1"', 'id = "example/chat-v1"\nroute = "alt"').replace(
                'route = "default"', 'route = "alt"').replace('amount = "0.25"', 'amount = "0.75"'))
            projected = project_source(source)
            self.assertEqual({row["route"]: [price["rates"][0]["amount"] for price in row["prices"]]
                              for row in projected["models"]}, {"default": ["0.25"], "alt": ["0.75"]})

    def test_rejects_non_table_optional_metadata(self):
        original = ROOT / "test" / "fixtures" / "example-catalog"
        for filename, field in (("providers/example-ai.toml", "links"), ("models/example-ai/chat-v1.toml", "limits")):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as parent:
                source, output = Path(parent) / "source", Path(parent) / "output"
                shutil.copytree(original, source)
                record = source / filename
                record.write_text(f'{field} = ["invalid"]\n' + record.read_text(), encoding="utf-8")
                with self.assertRaisesRegex(CatalogError, f"{filename}: Expected {field} to be a table"):
                    build(output, source)
                self.assertFalse(output.exists())

    def test_public_price_confirmation_cannot_move_to_another_model_or_price(self):
        source = ROOT / "curation"
        review = tomllib.loads((source / "browser-publication.toml").read_text())
        approvals = review["providers"]["deepinfra"]["price_confirmations"]
        first = approvals["moonshotai/Kimi-K3.1-Pro"]
        second = approvals["openai/gpt-oss-120b"]
        original = first["source"]
        first["source"] = second["source"]
        with self.assertRaisesRegex(CatalogError, "exact deployment"):
            project_source(source, review)
        first["source"] = original
        first["sha256"] = "0" * 64
        with self.assertRaisesRegex(CatalogError, "unchanged observation"):
            project_source(source, review)

    def test_public_projection_only_exposes_reviewed_facts(self):
        with tempfile.TemporaryDirectory() as parent:
            source = ROOT / "curation"
            review = source / "browser-publication.toml"
            output = Path(parent) / "public"
            data = build(output, source, public_review=review)
            self.assertEqual(data["mode"], "public")
            directory = json.loads((output / "providers.json").read_bytes())
            self.assertEqual(directory["schemaVersion"], 1)
            self.assertEqual(directory["providers"], [
                {"id": row["id"], "name": row["name"],
                 "modelCount": sum(model["provider"] == row["id"] for model in data["models"]),
                 "publishedModels": sum(model["provider"] == row["id"] for model in data["models"])}
                for row in data["providers"]
            ])
            assets = browser_assets(output)
            declaration = next(line for line in (assets / "app.js").read_text().splitlines()
                               if line.startswith("const brandMarks = "))
            marks = json.loads(declaration.removeprefix("const brandMarks = ").removesuffix(";"))
            names = {p.name for p in assets.iterdir() if p.name not in ASSETS and p.suffix in {".svg", ".png"}}
            self.assertEqual(names, {mark["file"] for mark in marks})
            self.assertEqual(names, {mark.name for mark in (ROOT / "site" / "marks").iterdir()
                                     if mark.suffix in {".svg", ".png"}})
            provider_marks = {mark["provider"]: mark for mark in marks if "provider" in mark}
            developer_marks = {mark["developer"]: mark for mark in marks if "developer" in mark}
            self.assertEqual({key: mark["provider_name"] for key, mark in provider_marks.items()},
                             {provider["id"]: provider["name"] for provider in data["providers"]})
            self.assertEqual(set(developer_marks) | {"InclusionAI", "MagicPath", "Nex AGI", "Particle AI", "Prime Intellect", "Salesforce", "Thinking Machines"},
                             {model["developer"] for model in data["models"]})
            self.assertNotEqual(provider_marks["tencent-tokenhub"]["file"], developer_marks["Tencent"]["file"])
            self.assertNotEqual(provider_marks["gemini"]["file"], developer_marks["Google"]["file"])
            self.assertNotEqual(provider_marks["amazon-bedrock"]["file"], developer_marks["Amazon"]["file"])
            for name in names:
                self.assertEqual((assets / name).read_bytes(), (ROOT / "site" / "marks" / name).read_bytes())
            self.assertEqual(len(data["providers"]), 20)
            self.assertEqual(len(data["models"]), 194)
            self.assertEqual(data["setupGeneration"], "1/4")
            pins = json.loads((ROOT / "test/fixtures/catalog-comparison-v1/pins.json").read_bytes())
            outside = sorted([m["provider"], m["route"], m["id"]] for m in data["models"] if not m["inSetup"])
            self.assertEqual(outside, sorted(pins["browserUpdate"]["additions"]))
            self.assertEqual(len(outside), 63)
            self.assertEqual(sum(len(model["prices"]) for model in data["models"]), 350)
            self.assertFalse(any("pricingIncomplete" in model for model in data["models"]))
            self.assertEqual(sum(bool(model["prices"]) for model in data["models"]), 187)
            self.assertFalse(any("superseded_by" in price for model in data["models"] for price in model["prices"]))
            self.assertEqual([model["id"] for model in data["models"] if model["provider"] == "openrouter"],
                             ["anthropic/claude-opus-5.6", "anthropic/claude-sonnet-5.6",
                              "deepseek/deepseek-v3.2:tee", "deepseek/deepseek-v4.1-flash-1214:tee",
                              "deepseek/deepseek-v4.1-flash-1214", "google/gemini-helium", "juice/juice-1",
                              "meta/muse-ember-1.1", "meta/muse-glimmer-1.5:tee", "meta/muse-glimmer-1.5",
                              "mistralai/mistral-5-flash", "mistralai/mistral-5-nano",
                              "mistralai/mistral-nemo:tee", "moonshotai/kimi-k3.1-pro:tee",
                              "moonshotai/kimi-k3.2-flash", "nex-agi/nex-ic", "openai/gpt-6.3-astra",
                              "openai/gpt-oss-120b:tee", "particle-ai/particle-1:free",
                              "prime-intellect/intellect-4:free", "prime-intellect/intellect-4",
                              "qwen/qwen3-30b-a3b-instruct-2507:tee", "qwen/qwen3-coder-next:tee",
                              "qwen/qwen3-vl-30b-a3b-instruct:tee", "qwen/qwen4-35b-a3b",
                              "subquadratic/subq-savant-1.5", "tencent/hy4.1-flash:tee", "tencent/hy4.1-flash",
                              "thinkingmachines/inkling-2-small:tee", "z-ai/glm-5.3:tee", "z-ai/glm-5.4:tee"])
            self.assertNotIn("https://openrouter.ai/api/v1/models",
                             {source["sourceUrl"] for source in data["sources"].values()})
            self.assertNotIn("openrouter-public-inventory-recheck-2026-12-17", data["sources"])
            astra = [model for model in data["models"] if model["name"] == "GPT-6.3 Astra"]
            self.assertEqual(len(astra), 4)
            for model in astra:
                self.assertEqual(model["developer"], "OpenAI")
                self.assertEqual(len(model["prices"]), 2)
                self.assertEqual(model["capabilities"]["audioInput"], model["provider"] != "amazon-bedrock")
                self.assertNotIn("streamingVerified", model["capabilities"])
                if model["provider"] == "openrouter":
                    self.assertTrue(all(price["observation_only"] for price in model["prices"]))
                    self.assertEqual(model["reasoning"]["status"], "advertised")
                    self.assertEqual(model["toolCalling"]["status"], "advertised")
            self.assertTrue(all(model["developer"] for model in data["models"]))
            hosted = next(model for model in data["models"] if model["provider"] == "amazon-bedrock"
                          and model["id"] == "us.anthropic.claude-opus-5-5")
            self.assertEqual(hosted["developer"], "Anthropic")
            self.assertEqual(hosted["toolCalling"]["status"], "documented")
            evren = {model["id"]: model["toolCalling"]["status"]
                     for model in data["models"] if model["provider"] == "evren"}
            self.assertEqual(evren, {
                "deepseek-v4.1-flash": "verified", "gemma-4-26b-moe": "advertised",
                "qwen3.8-flash-next": "verified", "qwen3-vl-30b": "verified",
            })
            for model in data["models"]:
                for section in ("toolCalling", "capabilities", "cache", "reasoning"):
                    self.assertNotIn("unverified", model.get(section, {}).values())
                if "toolCalling" not in model:
                    continue
                calling = model["toolCalling"]
                self.assertIn(calling["status"], {"verified", "documented", "advertised", "unsupported"})
                if "sourceRef" in calling:
                    self.assertIn(calling["sourceRef"], data["sources"])
            self.assertFalse(any("toolRoundTrip" in source for source in data["sources"].values()))
            self.assertFalse(any("streamingConformance" in source for source in data["sources"].values()))
            exact_model = {(model["provider"], model["route"], model["id"]): model for model in data["models"]}
            self.assertNotIn("unverified", json.dumps(data).lower())
            for model in data["models"]:
                if not model["prices"]:
                    kind = {"nvidia": "developer_access", "alibaba": "plan_credits"}[model["provider"]]
                    self.assertEqual(model["billingBasis"]["kind"], kind)
                    self.assertIn(model["billingBasis"]["sourceRef"], data["sources"])
                else:
                    self.assertNotIn("billingBasis", model)
                for note in model.get("requestGuidance", {}).values():
                    self.assertIn(note["sourceRef"], data["sources"])
                if model["provider"] == "nvidia" and "super-vl" not in model["id"]:
                    self.assertEqual(model["toolCalling"]["status"], "unsupported")
                    self.assertFalse(model["capabilities"]["parallelTools"])
                    self.assertFalse(model["capabilities"]["structuredOutput"])
                if model["provider"] == "amazon-bedrock" and model["id"].startswith("qwen.qwen3-coder-"):
                    self.assertEqual(model["reasoning"]["status"], "unsupported")
            for title in ("Carbon", "Hydrogen", "Neon"):
                row = exact_model["gemini", "default", "gemini-4-" + title.lower()]
                self.assertEqual(row["name"], "Gemini " + title)
            for row in (m for m in data["models"] if m["provider"] == "openrouter"):
                routing = row["routing"]
                self.assertEqual(data["sources"][routing["sourceRef"]]["sourceUrl"],
                                 f"https://openrouter.ai/api/v1/models/{row['id']}/endpoints")
                self.assertGreater(routing["activeEndpoints"], 0)
            paid = exact_model["openrouter", "default", "prime-intellect/intellect-4"]
            free = exact_model["openrouter", "default", "prime-intellect/intellect-4:free"]
            self.assertEqual([r["amount"] for r in free["prices"][0]["rates"]], ["0", "0"])
            self.assertEqual(paid["cache"]["mode"], "automatic")
            self.assertNotIn("cache", free)
            self.assertEqual(free["routing"]["implicitEndpoints"], 0)
            self.assertEqual(free["reasoning"]["defaultEffort"], "max")
            self.assertTrue(free["reasoning"]["mandatory"])
            particle = exact_model["openrouter", "default", "particle-ai/particle-1:free"]
            self.assertFalse(particle["inSetup"])
            self.assertEqual(particle["routing"]["implicitEndpoints"], 0)
            self.assertIn("access", particle["requestGuidance"])
            self.assertNotIn("cache", particle)
            self.assertEqual(particle["limits"]["max_output_tokens"], "943718")
            self.assertEqual(particle["reasoning"]["defaultEffort"], "high")
            for provider, name, enabled, maximum in (
                    ("deepinfra", "tencent/Hy4.1-flash", False, "131072"),
                    ("openrouter", "tencent/hy4.1-flash", True, "65536")):
                hy = exact_model[provider, "default", name]
                self.assertEqual(hy["reasoning"]["defaultEnabled"], enabled)
                self.assertEqual(hy["limits"]["max_output_tokens"], maximum)
                self.assertEqual(hy["cache"]["mode"], "automatic")
            tee = exact_model["openrouter", "default", "deepseek/deepseek-v4.1-flash-1214:tee"]
            self.assertEqual(tee["limits"]["max_output_tokens"], "65536")
            glm_tee = exact_model["openrouter", "default", "z-ai/glm-5.4:tee"]
            self.assertEqual(glm_tee["capabilities"]["featureSources"]["parallelTools"],
                             glm_tee["routing"]["sourceRef"])
            self.assertGreater(glm_tee["routing"]["parallelToolEndpoints"], 0)
            glm = exact_model["deepinfra", "default", "zai-org/GLM-5.4"]
            self.assertEqual(glm["limits"], {"context_tokens": "1000000", "max_output_tokens": "131072"})
            self.assertTrue(glm["reasoning"]["mandatory"])
            self.assertEqual(glm["reasoning"]["defaultEffort"], "max")
            for row in data["models"]:
                if row["provider"] == "fireworks-ai":
                    context = {
                        "accounts/fireworks/models/hy4p1-flash": {"context_tokens": "524288"},
                        "accounts/fireworks/models/kimi-k3p2-flash": {"context_label": "1M"},
                    }.get(row["id"], {"context_tokens": "1048576"})
                    self.assertEqual(row["limits"], {**context, "output_bound": "remaining_context"})
            kimi = exact_model["deepinfra", "default", "moonshotai/Kimi-K3.1-Pro"]
            self.assertEqual(len(kimi["prices"]), 4)
            base, = [q for q in kimi["prices"] if q["scope"].endswith("undiscounted list")]
            self.assertEqual(data["sources"][base["evidence_ref"]]["sourceUrl"],
                             "https://api.deepinfra.com/models/moonshotai/Kimi-K3.1-Pro")
            flex, = [q for q in kimi["prices"] if q["scope"].endswith("Flex")]
            self.assertNotEqual(flex["evidence_ref"], base["evidence_ref"])
            self.assertEqual([v["amount"] for v in flex["rates"]], ["0.19", "1.9", "9.5"])
            inkling = exact_model["openrouter", "default", "thinkingmachines/inkling-2-small:tee"]
            self.assertEqual(inkling["developer"], "Thinking Machines")
            self.assertEqual(inkling["routing"]["implicitEndpoints"], 1)
            self.assertEqual(inkling["cache"]["mode"], "automatic")
            self.assertTrue(inkling["reasoning"]["mandatory"])
            self.assertEqual(inkling["reasoning"]["defaultEffort"], "high")
            self.assertEqual(inkling["reasoning"]["effortValues"], ["max", "high", "medium", "low", "minimal"])
            self.assertEqual(inkling["limits"]["max_output_tokens"], "471859")
            self.assertEqual(inkling["toolCalling"]["status"], "advertised")
            self.assertNotIn("streamingVerified", inkling["capabilities"])
            for model in ("deepseek-ai/DeepSeek-V4.1-Flash", "inclusionAI/Ling-3.3-flash",
                          "nvidia/NVIDIA-Nemotron-3.5-Super-VL"):
                caps = exact_model["deepinfra", "default", model]["capabilities"]
                self.assertFalse(caps["audioInput"])
                self.assertEqual(caps["videoInput"], model != "deepseek-ai/DeepSeek-V4.1-Flash")
            savant = exact_model["subq", "default", "subq-savant-1.4"]
            self.assertEqual(len(savant["prices"]), 2)
            for price in savant["prices"]:
                self.assertTrue(price["observation_only"])
                self.assertEqual(price["effective_until"], "2027-01-04T01:00:00Z")
                self.assertEqual({r["meter"]: r["amount"] for r in price["rates"]},
                                 {"input_tokens": "0.1" if "image" in price["scope"] else "0.05",
                                  "cache_read_tokens": "0.005", "output_tokens": "0.25"})
            direct = exact_model["deepinfra", "default", "meta-models/Muse-Glimmer-1.5-30B"]
            routed = exact_model["openrouter", "default", "meta/muse-glimmer-1.5"]
            self.assertEqual(direct["reasoning"]["defaultEffort"], "xhigh")
            self.assertEqual(routed["reasoning"]["defaultEffort"], "medium")
            self.assertNotIn("max_output_tokens", direct["limits"])
            self.assertEqual(routed["limits"]["max_output_tokens"], "943718")
            glimmer = exact_model["togetherai", "default", "meta-models/Muse-Glimmer-30B"]
            self.assertEqual(glimmer["limits"]["max_output_tokens"], "32768")
            self.assertFalse(glimmer["capabilities"]["videoInput"])
            mini = exact_model["togetherai", "default", "MiniMaxAI/MiniMax-M3.1-Flash"]
            self.assertTrue(mini["capabilities"]["videoInput"])
            self.assertEqual(mini["reasoning"]["effortValues"], ["low", "medium", "high", "xhigh", "max"])
            self.assertIn(mini["reasoning"]["effortSourceRef"], data["sources"])
            self.assertNotEqual(mini["reasoning"]["effortSourceRef"], mini["reasoning"]["sourceRef"])
            direct = exact_model["gemini", "default", "gemini-helium"]
            gateway = exact_model["openrouter", "default", "google/gemini-helium"]
            self.assertEqual(direct["reasoning"]["defaultEffort"], "high")
            self.assertEqual(gateway["reasoning"]["defaultEffort"], "medium")
            self.assertEqual(direct["cache"]["minPromptTokens"], 4096)
            self.assertEqual(direct["limits"], {"context_tokens": "1048576", "output_bound": "remaining_context",
                                                "default_output_tokens": "65536"})
            self.assertEqual(gateway["limits"]["max_output_tokens"], "65536")
            deepseek = exact_model["openrouter", "default", "deepseek/deepseek-v4.1-flash-1214"]
            self.assertEqual(deepseek["limits"]["max_output_tokens"], "393216")
            self.assertNotIn("setup_max_output_tokens", deepseek["limits"])
            self.assertNotIn("setup_output", deepseek["limitSources"])
            direct = exact_model["moonshotai", "default", "kimi-k3.2-flash"]
            routed = exact_model["openrouter", "default", "moonshotai/kimi-k3.2-flash"]
            self.assertEqual(direct["limits"]["max_output_tokens"], "1048576")
            self.assertEqual(routed["limits"]["max_output_tokens"], "943718")
            self.assertTrue(exact_model["xiaomi", "default", "mimo-v2.6-pro"]["capabilities"]["parallelTools"])
            self.assertNotIn("parallelTools", exact_model["xiaomi", "default", "mimo-v2.6-flash"]["capabilities"])
            for name in ("minimax-m4", "minimax-m3p1-flash", "glm-5p3-flash"):
                hosted = exact_model["fireworks-ai", "default", "accounts/fireworks/models/" + name]
                self.assertNotIn("audioInput", hosted["capabilities"])
            self.assertEqual(routed["routing"]["parallelToolEndpoints"], 3)
            self.assertTrue(routed["capabilities"]["parallelTools"])
            self.assertEqual([[r["amount"] for r in price["rates"]] for price in deepseek["prices"]],
                             [["0.003", "0.15", "0.6"], ["0.006", "0.3", "1.2"]])
            for region in ("us", "global"):
                profile = exact_model["amazon-bedrock", "default", region + ".moonshotai.kimi-k3.2-flash"]
                self.assertTrue(profile["reasoning"]["mandatory"])
                self.assertEqual(profile["cache"]["minPromptTokens"], 256)
                self.assertEqual(profile["cache"]["minExplicitTtlSeconds"], 1800)
                self.assertEqual(profile["limits"], {"context_label": "1M"})
                self.assertEqual(len(profile["prices"]), 3)
            flash = exact_model["fireworks-ai", "default", "accounts/fireworks/models/kimi-k3p2-flash"]
            self.assertTrue(flash["reasoning"]["toggle"])
            self.assertEqual(flash["cache"]["mode"], "automatic")
            flex = [p for p in flash["prices"] if p["scope"].startswith("Flex")]
            self.assertEqual([(p["starts_on"], p["rates"][0]["amount"]) for p in flex],
                             [("2026-12-31", "0"), ("2027-02-01", "0.003")])
            self.assertEqual(flex[0]["ends_on"], "2027-01-31")
            self.assertNotIn(("xai", "default", "grok-5-beta"), exact_model)
            for row in (m for m in data["models"] if m["provider"] == "moonshotai"):
                self.assertEqual(row["cache"]["mode"], "automatic")
                self.assertEqual(row["cache"]["automaticTtlSeconds"], [300, 3600])
                self.assertEqual(row["cache"]["defaultAutomaticTtlSeconds"], 300)
                self.assertNotIn("explicitTtlSeconds", row["cache"])
            self.assertEqual(routed["cache"]["mode"], "automatic")
            self.assertEqual(direct["reasoning"]["effortValues"], ["low", "medium", "high", "xhigh", "max"])
            self.assertNotIn(("openrouter", "default", "moonshotai/kimi-k3:tee"), exact_model)
            self.assertNotIn(("deepinfra", "default", "inclusionAI/Ling-3.2-flash"), exact_model)
            self.assertNotIn(("evren", "default", "gemma-4-31b"), exact_model)
            self.assertNotIn(("evren", "default", "glm-5.3"), exact_model)
            for provider, model, tier, prices in (
                    ("fireworks-ai", "accounts/fireworks/models/glm-5p4", "Spot", ["0.13", "0.7", "2.2"]),
                    ("deepinfra", "Qwen/Qwen4-35B-A3B", "promotional", ["0.0024", "0.048", "0.288"])):
                offer, = [q for q in exact_model[provider, "default", model]["prices"] if tier in q["scope"]]
                self.assertEqual([r["amount"] for r in offer["rates"]], prices)
            self.assertEqual(exact_model["openrouter", "default", "nex-agi/nex-ic"]
                             ["reasoning"]["status"], "no_effort_control")
            juice = exact_model["openrouter", "default", "juice/juice-1"]
            self.assertEqual(juice["developer"], "MagicPath")
            self.assertEqual(juice["reasoning"]["status"], "no_reasoning_parameter")
            self.assertNotIn("reasoning", juice["capabilities"])
            self.assertNotIn("toolCalling", juice)
            for model, amounts in {
                "juice/juice-1": ["4", "22"],
                "z-ai/glm-5.4:tee": ["0.25998", "1.4", "4.4"],
                "tencent/hy4.1-flash:tee": ["0.06", "0.6", "2.4"],
                "qwen/qwen4-35b-a3b": ["0.02", "0.15"],
                "mistralai/mistral-5-flash": ["0.02", "0.168", "0.48"],
                "mistralai/mistral-5-nano": ["0.01", "0.084", "0.24"],
                "meta/muse-ember-1.1": ["0.002", "0.07", "0.35"],
            }.items():
                row = exact_model["openrouter", "default", model]
                self.assertTrue(row["capabilities"]["vision"])
                if model == "qwen/qwen4-35b-a3b":
                    self.assertEqual(row["cache"]["mode"], "endpoint_dependent")
                    self.assertEqual((row["cache"]["implicitEndpoints"], row["cache"]["activeEndpoints"]), (17, 19))
                    self.assertEqual(row["routing"]["parallelToolEndpoints"], 18)
                    self.assertEqual(row["routing"]["toolEndpoints"], 19)
                    self.assertEqual((row["routing"]["minContext"], row["routing"]["maxContext"]), (262144, 1048576))
                    self.assertNotIn("promptCache", row["capabilities"])
                elif model == "juice/juice-1":
                    self.assertNotIn("cache", row)
                else:
                    self.assertEqual(row["cache"]["status"], "advertised")
                    self.assertEqual(row["cache"]["mode"], "automatic")
                    self.assertEqual(data["sources"][row["cache"]["sourceRef"]]["sourceUrl"],
                                     f"https://openrouter.ai/api/v1/models/{model}/endpoints")
                price, = row["prices"]
                self.assertTrue(price["observation_only"])
                self.assertEqual([rate["amount"] for rate in price["rates"]], amounts)
                self.assertEqual(data["sources"][price["evidence_ref"]]["sourceUrl"],
                                 "https://openrouter.ai/api/v1/model/" + row["id"])
                if model.startswith("mistralai/"):
                    self.assertEqual(row["reasoning"]["effortValues"], ["max", "high", "low"])
                    self.assertEqual(row["toolCalling"]["status"], "advertised")
                    self.assertEqual(row["limits"], {"context_tokens": "1048576", "max_output_tokens": "262144"})
            self.assertEqual(exact_model["openrouter", "default", "meta/muse-ember-1.1"]["limits"]["max_output_tokens"],
                             "943718")
            for model in ("mimo-v2.6-pro", "mimo-v2.6-flash", "mimo-v2.6-pro-ultraspeed"):
                xiaomi = exact_model["xiaomi", "default", model]
                for price in xiaomi["prices"]:
                    self.assertIn("waives the cache write fee for a limited time", " ".join(price["notes"]))
                    self.assertNotIn("cache_write_tokens", {rate["meter"] for rate in price["rates"]})
                cache = xiaomi["cache"]
                self.assertEqual(cache["mode"], "prefix_matching")
                self.assertEqual("exampleSourceRef" in cache, model == "mimo-v2.6-pro")
                if "exampleSourceRef" in cache:
                    self.assertIn("image-understanding", data["sources"][cache["exampleSourceRef"]]["sourceUrl"])
                self.assertEqual(data["sources"][cache["sourceRef"]]["sourceUrl"],
                                 "https://mimo.mi.com/docs/en-US/price/pay-as-you-go.md")
            for (provider, route, model), row in exact_model.items():
                if provider == "xai":
                    self.assertEqual(row["limits"]["default_visible_output_tokens"], "128000")
                    self.assertNotIn("max_output_tokens", row["limits"])
                if provider == "fireworks-ai" and "gpt-oss-" not in model:
                    self.assertTrue(row["capabilities"]["structuredOutput"])
                    if model.endswith(("minimax-m4", "minimax-m3p1-flash")):
                        self.assertEqual(row["capabilities"]["videoInput"], model.endswith("m3p1-flash"))
                if provider == "alibaba":
                    self.assertFalse(row["capabilities"]["audioInput"])
                    self.assertTrue(row["capabilities"]["parallelTools"])
                    basis = row["billingBasis"]
                    self.assertTrue(data["sources"][basis["usageSourceRef"]]["sourceUrl"].endswith(
                        "/token-plan-permissions-and-usage"))
                    if model in ("qwen3.8-flash", "qwen3.8-max"):
                        self.assertIn("22:00 to 08:00", basis["note"])
                        self.assertIn("Personal Edition offers a limited-time 60%", basis["note"])
                        self.assertTrue(data["sources"][basis["sourceRef"]]["sourceUrl"].endswith(
                            "/token-plan-personal-overview"))
                        self.assertEqual(row["reasoning"]["budgetTokens"], {"min": "1", "max": "262144"})
                        self.assertEqual(row["reasoning"]["defaultEffort"], "xhigh")
                        self.assertEqual(row["reasoning"]["effortAliases"]["high"], "xhigh")
                    elif model == "qwen4-35b-a3b":
                        self.assertIn("Personal and Team", basis["note"])
                        self.assertEqual(row["limits"]["output_labels_by_thinking"],
                                         {"enabled": "256K", "disabled": "128K"})
                        self.assertNotIn("max_output_tokens", row["limits"])
                        self.assertEqual(row["reasoning"]["defaultEffort"], "high")
                        self.assertIn("Singapore", row["requestGuidance"]["access"]["note"])
                    else:
                        self.assertNotIn("note", row["billingBasis"])
                    if model.startswith("qwen4-"):
                        self.assertEqual(row["cache"]["explicitTtlSeconds"], [300, 3600])
                        self.assertEqual(row["cache"]["defaultExplicitTtlSeconds"], 300)
                if provider == "subq":
                    self.assertFalse(row["capabilities"]["audioInput"])
                    self.assertFalse(row["capabilities"]["videoInput"])
                    self.assertIn("max_tokens above 16,000", row["requestGuidance"]["outputBudget"]["note"])
                if provider == "zai":
                    self.assertFalse(row["capabilities"]["audioInput"])
                    self.assertEqual(row["capabilities"]["videoInput"], model != "glm-5.3")
                if provider in {"meta", "subq"} or (provider == "deepseek" and model == "deepseek-flash"):
                    self.assertTrue(row["capabilities"]["parallelTools"])
            standard = exact_model["togetherai", "default", "deepseek-ai/DeepSeek-V4.1-Flash-1214"]
            spot = exact_model["togetherai", "default", standard["id"] + "-spot"]
            self.assertEqual(standard["limits"]["context_tokens"], "1000000")
            self.assertEqual(standard["toolCalling"]["status"], "documented")
            self.assertEqual(spot["limits"]["context_tokens"], "1048576")
            self.assertNotIn("toolCalling", spot)
            self.assertEqual(spot["cache"]["mode"], "automatic")
            self.assertEqual([[r["amount"] for r in p["rates"]] for p in spot["prices"]],
                             [["0.0015", "0.075", "0.3"]])
            for provider, name, size in (("subq", "subq-savant-1.4", "4000000"),
                                         ("amazon-bedrock", "us.xai.grok-4.7", "524288")):
                self.assertEqual(exact_model[provider, "default", name]["limits"],
                                 {"context_tokens": size, "output_bound": "remaining_context"})
            for model in ("deepseek/deepseek-flash", "deepseek-v4.1-flash-1214"):
                controls = exact_model["tencent-tokenhub", "default", model]["reasoning"]
                self.assertEqual(controls["effortValues"], ["none", "low", "high", "max"])
                self.assertTrue(controls["toggle"])
                self.assertEqual(controls["effortAliases"]["medium"], "high")
            self.assertNotIn(("togetherai", "default", "Qwen/Qwen4-Max"), exact_model)
            self.assertNotIn(("subq", "default", "subq-savant-1.5"), exact_model)
            savant = exact_model["openrouter", "default", "subquadratic/subq-savant-1.5"]
            self.assertNotIn("outputBudget", savant.get("requestGuidance", {}))
            self.assertEqual(savant["limits"], {"context_tokens": "4194304", "max_output_tokens": "32768"})
            self.assertEqual(savant["reasoning"]["defaultEffort"], "high")
            for family in ("opus", "sonnet"):
                native = exact_model["anthropic", "default", f"claude-{family}-5-6"]
                bedrock = exact_model["amazon-bedrock", "messages", f"us.anthropic.claude-{family}-5-6"]
                self.assertEqual(native["cache"]["minPromptTokens"], 512)
                self.assertEqual(native["reasoning"]["defaultEffort"], "medium")
                self.assertTrue(bedrock["reasoning"]["mandatory"])
                self.assertEqual(bedrock["cache"]["mode"], "explicit")
                self.assertNotIn("max_output_tokens", bedrock["limits"])
                if family == "opus":
                    self.assertIn("30-day", native["requestGuidance"]["access"]["note"])
                    self.assertIn("aws_review", bedrock["requestGuidance"]["access"]["note"])
            self.assertNotIn(("togetherai", "default", "Qwen/Qwen3.8-Flash"), exact_model)
            for row in data["models"]:
                if row["provider"] == "anthropic":
                    self.assertEqual(row["limits"], {"context_tokens": "1000000", "max_output_tokens": "128000"})
                    self.assertTrue(data["sources"][row["limitSources"]["context"]]["requiresAuthentication"])
                if "output_label" in row["limits"]:
                    self.assertNotIn("max_output_tokens", row["limits"])
                    self.assertIn("output", row["limitSources"])
            self.assertEqual(exact_model["minimax", "default", "MiniMax-M4"]["limits"]["output_label"], "256K")
            qwen = exact_model["alibaba", "default", "qwen4-max"]["reasoning"]
            self.assertEqual(qwen["effortValues"], ["none", "low", "high", "xhigh"])
            self.assertEqual(qwen["effortAliases"]["max"], "xhigh")
            self.assertIs(qwen["toggle"], True)
            self.assertEqual(qwen["budgetTokens"], {"min": "1", "max": "262144"})
            self.assertTrue(qwen["effortBudgetExclusive"])
            self.assertEqual(exact_model["alibaba", "default", "qwen4-max"]["limits"]["output_by_thinking"],
                             {"enabled": "262144", "disabled": "131072"})
            self.assertEqual(exact_model["togetherai", "default", "moonshotai/Kimi-K3"]["limits"]["output_bound"],
                             "remaining_context")
            native = exact_model["openai", "responses", "gpt-6.1-sol"]
            self.assertEqual(native["cache"]["mode"], "automatic_and_explicit")
            self.assertIs(native["capabilities"]["promptCache"], True)
            verified_stream = exact_model["evren", "default", "qwen3-vl-30b"]["capabilities"]
            self.assertIs(verified_stream["streamingVerified"], True)
            self.assertIs(verified_stream["vision"], True)
            self.assertIs(verified_stream["videoInput"], True)
            for model in evren:
                row = exact_model["evren", "default", model]
                self.assertEqual(row["cache"]["mode"], "automatic")
                controls = row["reasoning"]
                self.assertEqual(bool(controls.get("toggle")), model != "qwen3-vl-30b")
                self.assertEqual(bool(controls.get("effortForwarded")),
                                 model in {"deepseek-v4.1-flash", "qwen3.8-flash-next"})
                self.assertNotIn("effortValues", controls)
                if controls.get("effortForwarded"):
                    self.assertEqual(controls["effortAliases"], {"high": "xhigh"} if model.startswith("qwen")
                                     else {"medium": "high", "minimal": "low"})
            deepinfra = exact_model["deepinfra", "default", "deepseek-ai/DeepSeek-V4-Pro"]
            self.assertTrue(deepinfra["capabilities"]["structuredOutput"])
            self.assertEqual(deepinfra["reasoning"]["status"], "advertised")
            self.assertTrue(data["sources"][verified_stream["sourceRef"]]["requiresAuthentication"])
            self.assertIn("sourceRef", deepinfra["toolCalling"])
            for model in data["models"]:
                self.assertTrue(set(model["modelSources"]) <= data["sources"].keys())
                self.assertTrue(model["modelSources"])
                self.assertTrue({"context_tokens", "context_label"} & model["limits"].keys())
                self.assertTrue(set(model.get("limitSources", {}).values()) <= data["sources"].keys())
                for field in ("capabilities", "reasoning", "cache"):
                    feature = model.get(field, {})
                    if "sourceRef" in feature:
                        self.assertIn(data["sources"][feature["sourceRef"]]["method"],
                                      {"provider_api", "published_documentation"})
                if "context_label" in model["limits"]:
                    self.assertNotIn("context_tokens", model["limits"])
                    self.assertIn("context", model["limitSources"])
                if model["provider"] == "evren":
                    self.assertTrue(model["prices"])
                    self.assertTrue(all(price["observation_only"] and price["unit"] == "evren:CR"
                                        for price in model["prices"]))
            lifecycle = [model for model in data["models"] if model.get("lifecycle")]
            self.assertEqual({model["provider"] for model in lifecycle}, {"amazon-bedrock", "anthropic"})
            self.assertEqual(sum(model["provider"] == "anthropic" for model in lifecycle), 10)
            bedrock = {m["id"]: m for m in data["models"] if m["provider"] == "amazon-bedrock"}
            for identifier, threshold in (("us.moonshotai.kimi-k3", 256), ("us.moonshotai.kimi-k3.1", 256),
                                          ("us.zai.glm-5.3", 1024), ("us.zai.glm-5.4", 1024)):
                cache = bedrock[identifier]["cache"]
                self.assertEqual(cache["minPromptTokens"], threshold)
                self.assertEqual(cache["minExplicitTtlSeconds"], 1800)
                self.assertNotIn("explicitTtlSeconds", cache)
            for suffix, inputs in (("6.1-terra", ("1", "1.1")), ("6.2-sol", ("2", "2.2")),
                                   ("6.2-astra", ("8", "8.8"))):
                for region, cost in zip(("global", "us"), inputs):
                    item = bedrock[f"{region}.openai.gpt-{suffix}"]
                    self.assertEqual(item["route"], "responses")
                    self.assertEqual(item["limits"], {"context_tokens": "1050000", "max_output_tokens": "128000"})
                    self.assertEqual(item["cache"]["explicitTtlSeconds"], [1800])
                    self.assertTrue(item["reasoning"]["effortForwarded"])
                    prices = item["prices"]
                    self.assertEqual(len(prices), 4 if suffix == "6.2-astra" else 2)
                    self.assertEqual(next(r["amount"] for r in prices[0]["rates"] if r["meter"] == "input_tokens"),
                                     cost)
                    for short, long in zip(prices[::2], prices[1::2]):
                        self.assertEqual(short["max_input_tokens"], "272000")
                        self.assertEqual(long["min_input_tokens"], "272001")
                    for price in prices[2:]:
                        self.assertEqual(price["ends_on"], "2027-02-28")
                        self.assertIn("Ultrafast", price["scope"])
            self.assertEqual(sum(model["provider"] == "amazon-bedrock" for model in lifecycle), 38)
            self.assertEqual({model["id"] for model in lifecycle if model["lifecycle"]["status"] == "deprecated"},
                             {"mistral.devstral-2-123b", "qwen.qwen3-coder-480b-a35b-v1:0",
                              "us.moonshotai.kimi-k3", "us.zai.glm-5.3"})
            for model in lifecycle:
                if model["lifecycle"]["status"] == "deprecated":
                    expected = "2027-01-30" if model["id"].startswith("us.") else "2027-03-30"
                    self.assertEqual(model["lifecycle"]["retirementDate"], expected)
                    self.assertIn("access", model["requestGuidance"])
                else:
                    self.assertNotIn("retirementDate", model["lifecycle"])
                ref = model["lifecycle"]["evidenceRef"]
                self.assertIn(ref, model["modelSources"])
                self.assertEqual(data["sources"][ref]["method"], "published_documentation")
            self.assertFalse(any(source["sourceUrl"] == "https://api.deepinfra.com/models/list"
                                 for source in data["sources"].values()))
            for model, cached in (("openai/gpt-oss-120b", "0.0185"), ("zai-org/GLM-5.3-Flash", "0.03"),
                                  ("nvidia/NVIDIA-Nemotron-3.5-Super-VL", "0.02")):
                row = exact_model["deepinfra", "default", model]
                self.assertNotIn("pricingIncomplete", row)
                price, = row["prices"]
                self.assertEqual(data["sources"][price["evidence_ref"]]["sourceUrl"],
                                 "https://api.deepinfra.com/models/" + model)
                self.assertEqual(next(r["amount"] for r in price["rates"] if r["meter"] == "cache_read_tokens"), cached)

            changed = Path(parent) / "stale.toml"
            reviewed = date.fromisoformat(data["reviewedOn"])
            later = reviewed + timedelta(days=1)
            altered = review.read_text(encoding="utf-8").replace(f'reviewed_on = "{reviewed}"', f'reviewed_on = "{later}"')
            changed.write_text(altered, encoding="utf-8")
            unpublished = Path(parent) / "unpublished"
            with self.assertRaisesRegex(CatalogError, "Projection changed"):
                build(unpublished, source, public_review=changed)
            self.assertFalse(unpublished.exists())

    def test_marks_reject_active_elements_and_remote_references(self):
        with tempfile.TemporaryDirectory() as parent:
            path = Path(parent) / "mark.svg"
            for payload in ("<script/>", '<?xml-stylesheet href="https://example.com/style.css"?>',
                            '<path onclick="alert(1)"/>',
                            '<path fill="url(https://example.com/pattern.svg)"/>'):
                with self.subTest(payload=payload):
                    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg">{payload}</svg>')
                    with self.assertRaises(CatalogError):
                        read_mark(path, hashlib.sha256(path.read_bytes()).hexdigest())
            raster = path.with_suffix(".png")
            raster.write_text("<svg/>")
            with self.assertRaisesRegex(CatalogError, "Invalid PNG signature"):
                read_mark(raster, hashlib.sha256(raster.read_bytes()).hexdigest())
            raster.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
            digest = hashlib.sha256((ROOT / "site" / "marks" / "tencent.png").read_bytes()).hexdigest()
            with self.assertRaisesRegex(CatalogError, "Image differs from the reviewed bytes"):
                read_mark(raster, digest)
            with self.assertRaisesRegex(CatalogError, "Missing PNG end chunk"):
                read_mark(raster, hashlib.sha256(raster.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
