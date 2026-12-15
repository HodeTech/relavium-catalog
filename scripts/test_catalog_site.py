import hashlib
import json
from datetime import date, timedelta
from pathlib import Path
import re
import shutil
import tempfile
import unittest

from build_catalog_site import ASSETS, BRAND_MARKS_DECLARATION, ROOT, allowed_documentation, build, price_for_browser, project_source, read_mark
from catalog_prices import CatalogError, audit


def browser_assets(output):
    [root] = (output / "assets").iterdir()
    return root


class CatalogSiteTests(unittest.TestCase):
    def test_public_documentation_matches_exact_reviewed_hosts_without_queries(self):
        policy = {"documentation": ["docs.example.com"]}
        self.assertTrue(allowed_documentation("https://docs.example.com/pricing#reserved", policy))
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
            self.assertEqual(len(data["providers"]), summary["providers"])
            self.assertEqual(len(data["models"]), summary["models"])
            self.assertEqual(sum(len(model["prices"]) for model in data["models"]), summary["observations"])
            limit_refs = {ref for model in data["models"] for ref in model.get("limitSources", {}).values()}
            lifecycle_refs = {model["lifecycle"]["evidenceRef"] for model in data["models"] if model.get("lifecycle")}
            tool_refs = {model["toolCalling"]["sourceRef"] for model in data["models"]
                         if "sourceRef" in model["toolCalling"]}
            feature_refs = {model[field]["sourceRef"] for model in data["models"]
                            for field in ("capabilities", "reasoning", "cache") if "sourceRef" in model[field]}
            self.assertEqual(set(data["sources"]), set(evidence) | limit_refs | lifecycle_refs | tool_refs | feature_refs)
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
            self.assertEqual(set(developer_marks) | {"InclusionAI", "MagicPath", "Thinking Machines"},
                             {model["developer"] for model in data["models"]})
            self.assertNotEqual(provider_marks["tencent-tokenhub"]["file"], developer_marks["Tencent"]["file"])
            self.assertNotEqual(provider_marks["gemini"]["file"], developer_marks["Google"]["file"])
            self.assertNotEqual(provider_marks["amazon-bedrock"]["file"], developer_marks["Amazon"]["file"])
            for name in names:
                self.assertEqual((assets / name).read_bytes(), (ROOT / "site" / "marks" / name).read_bytes())
            self.assertEqual(len(data["providers"]), 20)
            self.assertEqual(len(data["models"]), 138)
            self.assertEqual([model["id"] for model in data["models"] if model["provider"] == "openrouter"],
                             ["deepseek/deepseek-v4.1-flash-1214", "juice/juice-1", "meta/muse-ember-1.1:free",
                              "openai/gpt-6.3-astra", "qwen/qwen3.8-flash-next", "qwen/qwen4-35b-a3b"])
            self.assertNotIn("https://openrouter.ai/api/v1/models",
                             {source["sourceUrl"] for source in data["sources"].values()})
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
                "deepseek-v4.1-flash": "verified", "gemma-4-31b": "verified",
                "qwen3.8-flash-next": "verified", "qwen3-vl-30b": "verified", "glm-5.3": "advertised",
            })
            for model in data["models"]:
                calling = model["toolCalling"]
                self.assertIn(calling["status"], {"verified", "documented", "advertised", "unsupported", "unverified"})
                if "sourceRef" in calling:
                    self.assertIn(calling["sourceRef"], data["sources"])
            self.assertFalse(any("toolRoundTrip" in source for source in data["sources"].values()))
            self.assertFalse(any("streamingConformance" in source for source in data["sources"].values()))
            exact_model = {(model["provider"], model["route"], model["id"]): model for model in data["models"]}
            juice = exact_model["openrouter", "default", "juice/juice-1"]
            flash_next = exact_model["openrouter", "default", "qwen/qwen3.8-flash-next"]
            self.assertEqual(juice["developer"], "MagicPath")
            self.assertEqual(juice["reasoning"], {"status": "unverified"})
            self.assertEqual(flash_next["developer"], "Alibaba Cloud")
            self.assertEqual(flash_next["reasoning"]["status"], "advertised")
            self.assertNotIn("effortForwarded", flash_next["reasoning"])
            self.assertTrue(flash_next["capabilities"]["videoInput"])
            self.assertTrue(flash_next["capabilities"]["structuredOutput"])
            for row in (juice, flash_next):
                self.assertTrue(row["capabilities"]["vision"])
                self.assertEqual(row["toolCalling"], {"status": "unverified"})
                self.assertEqual(row["cache"], {"mode": "unverified"})
                price, = row["prices"]
                self.assertTrue(price["observation_only"])
                self.assertEqual(data["sources"][price["evidence_ref"]]["sourceUrl"],
                                 "https://openrouter.ai/api/v1/model/" + row["id"])
            qwen = exact_model["alibaba", "default", "qwen4-max"]["reasoning"]
            self.assertEqual(qwen["effortValues"], ["none", "low", "high", "xhigh"])
            self.assertEqual(qwen["effortAliases"]["max"], "xhigh")
            self.assertIs(qwen["toggle"], True)
            self.assertEqual(qwen["budgetTokens"], {"min": "1", "max": "262144"})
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
                                 model in {"glm-5.3", "deepseek-v4.1-flash", "qwen3.8-flash-next"})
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
                    feature = model[field]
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
            self.assertEqual({model["provider"] for model in lifecycle}, {"amazon-bedrock", "togetherai"})
            self.assertEqual(len(lifecycle), 30)
            self.assertEqual({model["id"] for model in lifecycle if model["lifecycle"]["status"] == "deprecated"},
                             {"mistral.devstral-2-123b", "qwen.qwen3-coder-480b-a35b-v1:0",
                              "Qwen/Qwen4-Max", "Qwen/Qwen3.8-Flash"})
            for model in lifecycle:
                ref = model["lifecycle"]["evidenceRef"]
                self.assertIn(ref, model["modelSources"])
                self.assertEqual(data["sources"][ref]["method"], "published_documentation")
            self.assertFalse(any(source["sourceUrl"] == "https://api.deepinfra.com/models/list"
                                 for source in data["sources"].values()))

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
