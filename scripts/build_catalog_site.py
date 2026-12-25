"""Build the browser projection of a catalog without producing signed artifacts."""

import argparse
import base64
from collections import Counter, defaultdict
from datetime import date
import gzip
import hashlib
import json
from pathlib import Path
import re
import tempfile
import tomllib
from urllib.parse import urlsplit
from xml.etree import ElementTree

from catalog_prices import (CACHE_DETAILS, CONTEXT_LABEL, EDITORIAL_REASONING_FIELDS, CatalogError, audit_source,
                            positive, public_https, read_record, require, text, tool_calling_status)
from normalize_catalog import streaming_qualified

ROOT = Path(__file__).resolve().parents[1]
ASSETS = {
    "styles.css": "site/styles.css",
    "app.js": "site/app.js",
    "catalog.js": "site/catalog.js",
    "favicon.png": "site/favicon.png",
    "catalog-mark.png": "assets/brand/png/relavium-catalog-64.png",
    "apple-touch-icon.png": "assets/brand/png/relavium-catalog-180.png",
    "catalog-station.jpg": "assets/brand/catalog-station.jpg",
    "catalog-lost-trail.jpg": "assets/brand/catalog-lost-trail.jpg",
    "dm-sans.woff2": "assets/brand/fonts/dm-sans.woff2",
    "fraunces.woff2": "assets/brand/fonts/fraunces.woff2",
    "dm-sans-license.txt": "assets/brand/fonts/dm-sans-license.txt",
    "fraunces-license.txt": "assets/brand/fonts/fraunces-license.txt",
}
BRAND_MARKS_DECLARATION = b"const brandMarks = [];"
SVG_NAMESPACE = "{http://www.w3.org/2000/svg}"
SVG_TAGS = {"svg", "g", "defs", "clipPath", "path", "rect", "circle", "ellipse", "line", "polygon", "polyline"}
SVG_ATTRIBUTES = {
    "id", "viewBox", "width", "height", "d", "points", "transform", "clip-path",
    "fill", "fill-rule", "clip-rule", "stroke", "stroke-width", "stroke-linecap",
    "stroke-linejoin", "cx", "cy", "r", "rx", "ry", "x", "y", "x1", "y1", "x2", "y2",
}
SOURCE_FIELDS = ("sourceUrl", "retrievedAt", "effectiveFrom", "method")
LIMIT_FIELDS = ("context_tokens", "max_output_tokens", "setup_max_output_tokens")
DISPLAY_FLAGS = {
    "streaming": "streaming",
    "parallel_tools": "parallelTools",
    "vision": "vision",
    "audio_input": "audioInput",
    "video_input": "videoInput",
    "structured_output": "structuredOutput",
    "prompt_cache": "promptCache",
    "reasoning": "reasoning",
}


def price_for_browser(observation):
    price = {**observation}
    for field in ("min_input_tokens", "max_input_tokens"):
        if field in price:
            price[field] = str(price[field])
    price["rates"] = [{**rate, "per": str(rate["per"])} for rate in price["rates"]]
    return price


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def read_mark(path, digest):
    require(path.is_file() and not path.is_symlink(), path.name, "Expected an ordinary image file")
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, path.name, "Image differs from the reviewed bytes")
    if path.suffix == ".png":
        require(raw.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"), path.name, "Invalid PNG signature")
        require(raw.endswith(b"\0\0\0\0IEND\xaeB\x60\x82"), path.name, "Missing PNG end chunk")
        return raw
    try:
        document = raw.decode("utf-8")
        require(not any(marker in document for marker in ("<!", "<?", "\0")),
                path.name, "Expected a static SVG without declarations")
        root = ElementTree.fromstring(document)
    except (UnicodeError, ElementTree.ParseError) as error:
        raise CatalogError(f"{path.name}: Invalid SVG") from error
    require(root.tag == SVG_NAMESPACE + "svg", path.name, "Expected an SVG document")
    for element in root.iter():
        require(element.tag.startswith(SVG_NAMESPACE) and element.tag.removeprefix(SVG_NAMESPACE) in SVG_TAGS
                and element.attrib.keys() <= SVG_ATTRIBUTES, path.name, "Unexpected SVG element or attribute")
        for value in element.attrib.values():
            if "url" in value.lower():
                require(re.fullmatch(r"url\(#[\w-]+\)", value), path.name, "Expected a local SVG fragment")
    return raw


def brand_assets(data):
    site = ROOT / "site"
    registry = read_record(site, site / "brand-marks.toml", tomllib.loads)
    providers = {provider["id"]: provider["name"] for provider in data["providers"]}
    developers = {model.get("developer") for model in data["models"]}
    payloads, marks, filenames = {}, [], set()
    seen_providers, seen_developers = set(), set()
    for mark in registry["marks"]:
        name = mark["file"]
        require(text(name) and re.fullmatch(r"[a-z0-9-]+\.(?:svg|png)", name) and name not in filenames,
                "Browser brand marks", "Invalid or duplicate mark filename")
        filenames.add(name)
        provider = mark.get("provider")
        provider_name = mark.get("provider_name")
        developer = mark.get("developer")
        require((provider is None and provider_name is None) or (text(provider) and text(provider_name)),
                name, "Expected a provider ID and name together")
        require(developer is None or text(developer), name, "Expected a model developer name")
        require(text(provider) or text(developer), name, "Expected a provider or model developer")
        require(text(mark["owner"]) and
                all(public_https(mark[key]) for key in ("reference", "source")),
                name, "Invalid brand attribution")
        if provider is not None:
            require(provider not in seen_providers, name, "Duplicate provider brand mark")
            seen_providers.add(provider)
        if developer is not None:
            require(developer not in seen_developers, name, "Duplicate model developer brand mark")
            seen_developers.add(developer)
        provider_matches = provider is not None and providers.get(provider) == provider_name
        if provider_matches or (developer is not None and developer in developers):
            payloads[name] = read_mark(site / "marks" / name, mark["sha256"])
            marks.append({key: mark[key] for key in ("file", "owner", "reference", "provider", "provider_name", "developer")
                          if key in mark})
    return payloads, marks


def allowed_documentation(value, policy):
    if not public_https(value):
        return False
    url = urlsplit(value)
    pages = policy.get("documentation_pages", [])
    return (not url.query and url.port is None
            and (url.hostname in policy["documentation"] or (isinstance(pages, list) and value in pages)))


def allowed_evidence(record, policy):
    if record["method"] == "provider_api":
        return (record["sourceUrl"] in policy.get("public_feeds", []) or
                record["sourceUrl"] in policy.get("authenticated_feeds", []))
    return record["method"] == "published_documentation" and allowed_documentation(record["sourceUrl"], policy)


def confirmed_price(prices, confirmation, evidence, policy, provider, model, route):
    """Cite an exact public recheck of one unchanged tariff without rewriting its billing source."""
    require(isinstance(confirmation, dict) and set(confirmation) == {"source", "sha256"}
            and text(confirmation["source"]) and len(prices) == 1
            and hashlib.sha256(json_bytes(prices[0])).hexdigest() == confirmation["sha256"],
            model, "Price confirmation requires a single unchanged observation")
    ref = confirmation["source"]
    record = evidence.get(ref, {})
    require(record.get("provider") == provider and record.get("appliesTo") == model
            and record.get("metadataRoutes") == [route] and record.get("method") == "provider_api"
            and record.get("sourceSha256") and record["sourceUrl"] in policy.get("public_feeds", [])
            and not allowed_evidence(evidence[prices[0]["evidence_ref"]], policy),
            model, "Price confirmation requires a public, hashed API source for this exact deployment")
    return {**prices[0], "evidence_ref": ref}


def display_metadata(entry, evidence, policy, sources_used):
    def public_reference(ref):
        if ref in evidence and (policy is None or allowed_evidence(evidence[ref], policy)):
            sources_used.add(ref)
            return {"sourceRef": ref}
        return {}

    capabilities = entry["capabilities"]
    tools = {"status": tool_calling_status(capabilities)}
    if "tools" in capabilities:
        tools.update(public_reference(capabilities.get("tools_source_ref", capabilities.get("evidence_ref"))))

    result = {}
    for field, guidance in entry.get("request_guidance", {}).items():
        if source := public_reference(guidance["evidence_ref"]):
            result.setdefault("requestGuidance", {})[field] = {"note": guidance["note"], **source}
        elif field in {"access", "structuredOutput"}:
            raise CatalogError(f"{entry['id']}: Review {field} requirements before publication")
    if "billing_basis" in entry:
        basis = entry["billing_basis"]
        if source := public_reference(basis["evidence_ref"]):
            result["billingBasis"] = {**source, "kind": basis["kind"]}
            if "note" in basis:
                result["billingBasis"]["note"] = basis["note"]
            if "usage_evidence_ref" in basis:
                usage = public_reference(basis["usage_evidence_ref"])
                require(usage, entry["id"], "Review the Token Plan usage policy before publication")
                result["billingBasis"]["usageSourceRef"] = usage["sourceRef"]
    if tools["status"] == "verified" or (tools.get("sourceRef") and tools["status"] != "unverified"):
        result["toolCalling"] = tools

    flags = {name: capabilities[key] for key, name in DISPLAY_FLAGS.items() if key in capabilities}
    # Prefer the dedicated source and mode over a duplicate generic flag.
    if capabilities["status"] == "advertised" and entry["cache"].get("evidence_ref"):
        flags.pop("promptCache", None)
    if entry.get("reasoning_evidence_ref"):
        flags.pop("reasoning", None)
    # A more specific citation takes precedence. Never fall back to a generic
    # source when the review policy excludes the specific citation.
    sources = capabilities.get("feature_sources", {})
    citations = {}
    for field, name in DISPLAY_FLAGS.items():
        if name in flags:
            ref = sources.get(field, capabilities.get("evidence_ref"))
            if public_reference(ref):
                citations[name] = ref
            else:
                del flags[name]
    display_capabilities = {}
    if citations:
        primary = Counter(citations.values()).most_common(1)[0][0]
        display_capabilities = {"status": capabilities["status"], "sourceRef": primary, **flags}
        others = {key: value for key, value in citations.items() if value != primary}
        if others:
            display_capabilities["featureSources"] = others
    if streaming_qualified(entry, evidence):
        display_capabilities["streaming"] = True
        display_capabilities["streamingVerified"] = True

    reasoning = entry["reasoning"]
    reasoning_source = public_reference(entry.get("reasoning_evidence_ref"))
    if display_capabilities:
        result["capabilities"] = display_capabilities
    if reasoning_source:
        controls = {key: value for key, value in reasoning.items()
                    if key in EDITORIAL_REASONING_FIELDS or key in {"effortValues", "toggle"}}
        for field in ("budgetTokens", "effortRange"):
            if field in reasoning:
                controls[field] = {key: str(value) for key, value in reasoning[field].items()}
        if "effort_evidence_ref" in reasoning:
            source = public_reference(reasoning["effort_evidence_ref"])
            if source:
                controls["effortSourceRef"] = source["sourceRef"]
            else:
                for field in ("effortValues", "effortAliases", "defaultEffort", "toggleEffortValues"):
                    controls.pop(field, None)
                if "toggleEffortValues" in reasoning:
                    controls.pop("toggle", None)
        result["reasoning"] = {"status": reasoning["status"], **reasoning_source, **controls}

    if "routing" in entry and (source := public_reference(entry["routing"]["evidence_ref"])):
        result["routing"] = {**source, **{k: v for k, v in entry["routing"].items() if k != "evidence_ref"}}

    cache = entry["cache"]
    cache_source = public_reference(cache.get("evidence_ref"))
    if cache_source:
        details = {key: value for key, value in cache.items() if key in CACHE_DETAILS}
        result["cache"] = {"mode": cache["mode"], **cache_source, **details}
        if example := public_reference(cache.get("implicit_example_ref")):
            result["cache"]["exampleSourceRef"] = example["sourceRef"]
        if cache.get("status") == "advertised":
            result["cache"]["status"] = "advertised"
            if cache["mode"] == "endpoint_dependent":
                result["cache"].update({key: cache[key] for key in ("implicitEndpoints", "activeEndpoints")})
    return result


def annotate_setup(result, reference):
    """Expose exact membership only, using the reviewed immutable stable bundle."""
    where = "Browser setup reference"
    require(isinstance(reference, dict) and positive(reference.get("epoch"))
            and positive(reference.get("sequence")), where, "Expected a stable setup generation")
    epoch, sequence = reference["epoch"], reference["sequence"]
    path = ROOT / "releases" / "stable" / f"{epoch}-{sequence}" / "offline.json"
    package = read_record(ROOT, path, json.loads)
    try:
        payload = base64.b64decode(package["bundle"], validate=True)
    except (KeyError, ValueError, TypeError) as error:
        raise CatalogError(f"{where}: Invalid offline bundle") from error
    require(hashlib.sha256(payload).hexdigest() == reference.get("bundle_sha256"),
            where, "Setup bundle differs from the reviewed digest")
    bundle = json.loads(gzip.decompress(payload))
    require((bundle["channel"], bundle["epoch"], bundle["sequence"]) == ("stable", epoch, sequence),
            where, "Setup generation mismatch")
    routes = {(provider["id"], row.get("route", "default"), row["id"])
              for provider in bundle["providers"] for row in provider["models"]}
    result["setupGeneration"] = f"{epoch}/{sequence}"
    for row in result["models"]:
        row["inSetup"] = (row["provider"], row["route"], row["id"]) in routes


def project_source(source, review=None):
    _summary, groups, evidence, provider_records, model_records = audit_source(source, include_all_evidence=True)
    prices = defaultdict(list)
    for (provider, model, route, _scope, _unit), observations in groups.items():
        prices[provider, route, model].extend(price_for_browser(row) for row in observations)

    providers, models = [], []
    sources_used = set()
    policies = review["providers"] if review is not None else None
    model_sources = defaultdict(list)
    model_routes = defaultdict(set)
    for _path, provider, model, route, _entry in model_records:
        model_routes[provider, model].add(route)
    developers = {}
    if policies is not None:
        try:
            reviewed_on = date.fromisoformat(review["reviewed_on"])
        except (KeyError, TypeError, ValueError) as exc:
            raise CatalogError("Browser source review: Expected an ISO review date") from exc
        require(policies and policies.keys() <= provider_records.keys(), "Browser source review", "Unknown provider")
        exact_models = {(provider, model) for _path, provider, model, _route, _entry in model_records}
        for provider, policy in policies.items():
            confirmations = policy.get("price_confirmations", {})
            require(isinstance(confirmations, dict)
                    and all((provider, model) in exact_models and len(model_routes[provider, model]) == 1
                            and model not in policy.get("excluded_models", [])
                            and ("included_models" not in policy or model in policy["included_models"])
                            for model in confirmations), provider, "Expected unambiguous public model prices")
            if "included_models" in policy:
                included = policy["included_models"]
                require(isinstance(included, list) and included and "excluded_models" not in policy
                        and all(text(model) and (provider, model) in exact_models for model in included)
                        and len(set(included)) == len(included), provider, "Invalid public model selection")
            for developer, model_ids in policy.get("models_by_developer", {}).items():
                require(text(developer) and isinstance(model_ids, list), provider, "Invalid model developer group")
                for model in model_ids:
                    key = (provider, model)
                    require(text(model) and key in exact_models and key not in developers,
                            provider, "Unknown or duplicate model developer assignment")
                    developers[key] = developer
        for key, record in evidence.items():
            policy = policies.get(record["provider"])
            if policy is not None and allowed_evidence(record, policy):
                model_sources[record["provider"], record["appliesTo"]].append(key)
    for provider, entry in provider_records.items():
        if policies is not None and provider not in policies:
            continue
        routes = [{"id": "default", "protocol": entry.get("protocol")}, *entry.get("routes", [])]
        require(text(entry.get("name")) and all(text(route.get("protocol")) for route in routes),
                provider, "Missing provider name or route protocol")
        links = entry.get("links", {})
        require(isinstance(links, dict), f"providers/{provider}.toml", "Expected links to be a table")
        docs = links.get("docs")
        approved_url = public_https(docs) if policies is None else allowed_documentation(docs, policies[provider])
        providers.append({
            "id": entry["id"],
            "name": entry["name"],
            "docs": docs if approved_url else None,
            "routes": [{"id": route["id"], "protocol": route["protocol"]} for route in routes],
        })
    for path, provider, model, route, entry in model_records:
        default_evidence_routes = [] if len(model_routes[provider, model]) > 1 else [route]
        if policies is not None:
            policy = policies.get(provider)
            if (policy is None or model in policy.get("excluded_models", [])
                    or ("included_models" in policy and model not in policy["included_models"])):
                continue
            require("availability" not in entry.get("request_guidance", {}) and entry.get("status") != "retired", path,
                    "Recheck the unavailable deployment before restoring public selection")
            # Use the review date for reproducible historical builds. A date
            # without a time calls for review, not an invented UTC cutoff.
            if "retirement_date" in entry:
                require(reviewed_on < date.fromisoformat(entry["retirement_date"]), path,
                        "Recheck public selection at the announced retirement date")
            model_refs = [ref for ref in model_sources[provider, model]
                          if route in evidence[ref].get("metadataRoutes", default_evidence_routes)]
            inventory = policy.get("inventory")
            if (inventory in model_sources[provider, provider]
                    and route in evidence[inventory].get("metadataRoutes", default_evidence_routes)):
                model_refs = [*model_refs, inventory]
            require(model_refs, path, "A public model requires an approved inventory or exact model source")
        require(text(entry.get("name")) and text(entry.get("kind")), path, "Missing model name or kind")
        input_limits = entry.get("limits", {})
        require(isinstance(input_limits, dict), path, "Expected limits to be a table")
        limits = {}
        for field in LIMIT_FIELDS:
            value = input_limits.get(field)
            if value is not None:
                require(positive(value), path, f"Invalid {field}")
                limits[field] = str(value)
        for label, numeric in (("context_label", "context_tokens"), ("output_label", "max_output_tokens")):
            shorthand = input_limits.get(label)
            if shorthand is not None:
                require(isinstance(shorthand, str) and CONTEXT_LABEL.fullmatch(shorthand)
                        and numeric not in limits, path, f"Invalid or conflicting {label} shorthand")
                limits[label] = shorthand
        if "output_by_thinking" in input_limits:
            limits["output_by_thinking"] = {key: str(value) for key, value in input_limits["output_by_thinking"].items()}
        if "output_labels_by_thinking" in input_limits:
            limits["output_labels_by_thinking"] = input_limits["output_labels_by_thinking"]
        if "output_bound" in input_limits:
            limits["output_bound"] = input_limits["output_bound"]
            if "default_output_tokens" in input_limits:
                limits["default_output_tokens"] = str(input_limits["default_output_tokens"])
        if "default_visible_output_tokens" in input_limits:
            limits["default_visible_output_tokens"] = str(input_limits["default_visible_output_tokens"])
        limit_sources = {}
        for field, fields in (("context", ("context_tokens", "context_label")),
                              ("setup_output", ("setup_max_output_tokens",)),
                              ("output", ("max_output_tokens", "output_label", "output_by_thinking", "output_bound",
                                          "output_labels_by_thinking", "default_visible_output_tokens"))):
            ref = input_limits.get(f"{field}_evidence_ref")
            if ref is None:
                continue
            record = evidence.get(ref) if text(ref) else None
            route_wide = field == "output" and ("output_bound" in limits or "default_visible_output_tokens" in limits)
            targets = {model, provider} if route_wide else {model}
            require(record and record["provider"] == provider and record["appliesTo"] in targets
                    and route in record.get("metadataRoutes", default_evidence_routes)
                    and any(field in limits for field in fields), path, f"Invalid {field} limit evidence")
            if policies is not None:
                require(allowed_evidence(record, policy), path, f"Unreviewed {field} limit evidence")
            limit_sources[field] = ref
        model_prices = prices[provider, route, model]
        if policies is not None:
            model_prices = [price for price in model_prices if "superseded_by" not in price]
            confirmations = policy.get("price_confirmations", {})
            if model in confirmations:
                # A list-price confirmation cannot authorize or hide a different service tier.
                pending = [price for price in model_prices
                           if not allowed_evidence(evidence[price["evidence_ref"]], policy)]
                confirmed = confirmed_price(pending, confirmations[model], evidence, policy, provider, model, route)
                model_prices = [confirmed if price is pending[0] else price for price in model_prices]
        row = {
            "provider": provider,
            "id": model,
            "name": entry["name"],
            "kind": entry["kind"],
            "route": route,
            "limits": limits,
            "prices": model_prices,
            **display_metadata(entry, evidence, policy if policies is not None else None, sources_used),
        }
        if policies is not None:
            developer = developers.get((provider, model), policy.get("model_developer"))
            require(text(developer), path, "A public model requires a developer attribution")
            row["developer"] = developer
            row["modelSources"] = sorted(set(model_refs))
            row["prices"] = [price for price in model_prices if allowed_evidence(evidence[price["evidence_ref"]], policy)]
            if len(row["prices"]) != len(model_prices):
                row["pricingIncomplete"] = True
            sources_used.update(row["modelSources"])
        lifecycle_ref = entry.get("lifecycle_evidence_ref")
        status = entry.get("status")
        # Public lifecycle facts use the exact deployment evidence already in the reviewed projection.
        if status in ("active", "deprecated", "retired") and lifecycle_ref is not None and (
                policies is None or lifecycle_ref in model_refs):
            row["lifecycle"] = {"status": status, "evidenceRef": lifecycle_ref}
            if "retirement_date" in entry:
                row["lifecycle"]["retirementDate"] = entry["retirement_date"]
            sources_used.add(lifecycle_ref)
        if limit_sources:
            row["limitSources"] = limit_sources
            sources_used.update(limit_sources.values())
        sources_used.update(price["evidence_ref"] for price in row["prices"])
        models.append(row)

    if policies is not None:
        published_providers = {row["provider"] for row in models}
        providers = [row for row in providers if row["id"] in published_providers]
        used_routes = {(row["provider"], row["route"]) for row in models}
        for provider in providers:
            provider["routes"] = [route for route in provider["routes"] if (provider["id"], route["id"]) in used_routes]
    sources = {key: {field: evidence[key][field] for field in SOURCE_FIELDS if field in evidence[key]}
               for key in sorted(sources_used)}
    result = {"schema": 1, "mode": "draft", "providers": providers, "models": models, "sources": sources}
    if review is not None:
        for key, source in sources.items():
            policy = policies[evidence[key]["provider"]]
            if source.get("sourceUrl") in policy.get("authenticated_feeds", []):
                source["requiresAuthentication"] = True
        if "setup" in review:
            annotate_setup(result, review["setup"])
        result.update(mode="public", reviewedOn=review["reviewed_on"], reviewOwner=review["review_owner"])
    return result


def project_demo():
    provider_specs = (
        ("alder-inference", "Alder Inference", "openai-chat"),
        ("cairn-models", "Cairn Models", "anthropic-messages"),
        ("lumen-compute", "Lumen Compute", "openai-responses"),
        ("stillwater-ai", "Stillwater AI", "openai-chat"),
    )
    model_specs = (
        ("alder-inference", "quill-2", "Quill 2", 128000, 16384, "0.55", "2.40"),
        ("alder-inference", "quill-2-mini", "Quill 2 Mini", 64000, 8192, "0.15", "0.60"),
        ("cairn-models", "meridian-3", "Meridian 3", 200000, 32000, "2.80", "12"),
        ("cairn-models", "meridian-3-air", "Meridian 3 Air", 96000, 12000, "0.40", "1.60"),
        ("lumen-compute", "atlas-1", "Atlas 1", 1000000, 65536, "1.25", "8"),
        ("lumen-compute", "atlas-1-fast", "Atlas 1 Fast", 256000, 32000, "0", "1.25"),
        ("stillwater-ai", "harbor-4", "Harbor 4", 128000, 16000, "4", "12"),
        ("stillwater-ai", "harbor-4-mini", "Harbor 4 Mini", None, None, None, None),
    )
    providers = [
        {"id": key, "name": name, "docs": None, "routes": [{"id": "default", "protocol": protocol}]}
        for key, name, protocol in provider_specs
    ]
    models, sources = [], {}
    for provider, model, name, context, output, input_rate, output_rate in model_specs:
        prices = []
        if input_rate is not None:
            credit = provider == "stillwater-ai"
            source = "sample-" + provider
            sources[source] = {"retrievedAt": "2026-12-06T00:00:00Z", "method": "synthetic"}
            observation = {
                "evidence_ref": source,
                "route": "default",
                "unit": "stillwater-ai:CR" if credit else "USD",
                "scope": "Example realtime tariff",
                "observation_only": credit,
                "rates": [
                    {"meter": meter, "amount": amount, "per": 1000000, "quantity_unit": "tokens"}
                    for meter, amount in (("input_tokens", input_rate), ("output_tokens", output_rate))
                ],
            }
            if model == "atlas-1":
                observation["scope"] = "Example realtime tariff, prompts up to 256,000 tokens"
                observation["max_input_tokens"] = 256000
            prices.append(price_for_browser(observation))
        limits = {"context_tokens": str(context), "max_output_tokens": str(output)} if context is not None else {}
        models.append({"provider": provider, "id": model, "name": name, "kind": "chat",
                       "route": "default", "limits": limits, "prices": prices})
    return {"schema": 1, "mode": "demo", "providers": providers, "models": models, "sources": sources}


def build(output, source=None, *, public_review=None):
    if output.exists() or output.is_symlink():
        raise CatalogError("Catalog site: Choose a new output directory")
    review = read_record(public_review.parent, public_review, tomllib.loads) if public_review is not None else None
    require(review is None or source is not None, "Browser source review", "Public builds require source records")
    data = project_demo() if source is None else project_source(source, review)
    projection = json_bytes(data)
    if review is not None:
        digest = hashlib.sha256(projection).hexdigest()
        require(digest == review["projection_sha256"], "Browser source review",
                f"Projection changed; review the public facts before recording their digest ({digest})")
    payloads = {name: (ROOT / path).read_bytes() for name, path in ASSETS.items()}
    images, marks = brand_assets(data)
    app = payloads["app.js"]
    require(app.count(BRAND_MARKS_DECLARATION) == 1, "Browser app", "Expected one brand mark declaration")
    payloads["app.js"] = app.replace(BRAND_MARKS_DECLARATION, b"const brandMarks = " + json_bytes(marks).rstrip() + b";")
    payloads.update(images)
    payloads["catalog.json"] = projection
    # Version the data and code as a unit for caches that outlive a deployment.
    identity = hashlib.sha256()
    for name, content in payloads.items():
        identity.update(name.encode("ascii") + b"\0" + hashlib.sha256(content).digest())
    version = identity.hexdigest()[:24]
    # Assemble the candidate on the target volume before making it visible.
    with tempfile.TemporaryDirectory(prefix=".catalog-site-", dir=output.parent) as temp:
        candidate = Path(temp) / "site"
        assets = candidate / "assets" / version
        assets.mkdir(parents=True)
        for name, content in payloads.items():
            (assets / name).write_bytes(content)
        for name in ("index.html", "404.html"):
            template = (ROOT / "site" / name).read_text(encoding="utf-8")
            (candidate / name).write_text(template.replace("CATALOG_ASSET_VERSION", version), encoding="utf-8")
        if review is not None:
            counts = Counter(model["provider"] for model in data["models"])
            (candidate / "providers.json").write_bytes(json_bytes({
                "schemaVersion": 1,
                "providers": [
                    {"id": provider["id"], "name": provider["name"], "modelCount": counts[provider["id"]],
                     "publishedModels": counts[provider["id"]]}
                    for provider in data["providers"]
                ],
            }))
        candidate.rename(output)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new site directory inside an existing parent")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--source", type=Path, help="validated draft records for local exploration")
    mode.add_argument("--demo", action="store_true", help="synthetic web preview suitable for a public demo")
    parser.add_argument("--public-review", type=Path, help="review record and digest for publishing the source projection")
    args = parser.parse_args()
    try:
        data = build(args.output, args.source, public_review=args.public_review)
    except (CatalogError, OSError, TypeError, KeyError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{data['mode']} site · {len(data['providers'])} providers · {len(data['models'])} models · {args.output}")


if __name__ == "__main__":
    main()
