"""Build the browser projection of a catalog without producing signed artifacts."""

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import tempfile

from catalog_prices import CatalogError, audit_source, positive, public_https, require, text

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ("styles.css", "app.js", "catalog.js")
SOURCE_FIELDS = ("sourceUrl", "retrievedAt", "effectiveFrom", "method")
LIMIT_FIELDS = ("context_tokens", "max_output_tokens")


def price_for_browser(observation):
    price = {**observation}
    for field in ("min_input_tokens", "max_input_tokens"):
        if field in price:
            price[field] = str(price[field])
    price["rates"] = [{**rate, "per": str(rate["per"])} for rate in price["rates"]]
    return price


def project_draft(source):
    _summary, groups, evidence, provider_records, model_records = audit_source(source)
    prices = defaultdict(list)
    for (provider, model, _route, _scope, _unit), observations in groups.items():
        prices[provider, model].extend(price_for_browser(row) for row in observations)

    providers, models = [], []
    for provider, entry in provider_records.items():
        routes = [{"id": "default", "protocol": entry.get("protocol")}, *entry.get("routes", [])]
        require(text(entry.get("name")) and all(text(route.get("protocol")) for route in routes),
                provider, "Missing provider name or route protocol")
        links = entry.get("links", {})
        require(isinstance(links, dict), f"providers/{provider}.toml", "Expected links to be a table")
        docs = links.get("docs")
        providers.append({
            "id": entry["id"],
            "name": entry["name"],
            "docs": docs if public_https(docs) else None,
            "routes": [{"id": route["id"], "protocol": route["protocol"]} for route in routes],
        })
    for path, provider, model, route, entry in model_records:
        require(text(entry.get("name")) and text(entry.get("kind")), path, "Missing model name or kind")
        input_limits = entry.get("limits", {})
        require(isinstance(input_limits, dict), path, "Expected limits to be a table")
        limits = {}
        for field in LIMIT_FIELDS:
            value = input_limits.get(field)
            if value is not None:
                require(positive(value), path, f"Invalid {field}")
                limits[field] = str(value)
        models.append({
            "provider": provider,
            "id": model,
            "name": entry["name"],
            "kind": entry["kind"],
            "route": route,
            "limits": limits,
            "prices": prices[provider, model],
        })

    sources = {key: {field: evidence[key][field] for field in SOURCE_FIELDS if field in evidence[key]}
               for key in sorted(evidence)}
    return {"schema": 1, "mode": "draft", "providers": providers, "models": models, "sources": sources}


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


def build(output, source=None):
    if output.exists() or output.is_symlink():
        raise CatalogError("Catalog site: Choose a new output directory")
    data = project_demo() if source is None else project_draft(source)
    projection = json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"
    payloads = {name: (ROOT / "site" / name).read_bytes() for name in ASSETS}
    payloads["catalog.json"] = projection.encode("utf-8")
    # Version the data and code as a unit for caches that outlive a deployment.
    identity = hashlib.sha256()
    for name, content in payloads.items():
        identity.update(name.encode("ascii") + b"\0" + hashlib.sha256(content).digest())
    version = identity.hexdigest()[:24]
    index = (ROOT / "site" / "index.html").read_text(encoding="utf-8").replace("CATALOG_ASSET_VERSION", version)
    # Assemble the candidate on the target volume before making it visible.
    with tempfile.TemporaryDirectory(prefix=".catalog-site-", dir=output.parent) as temp:
        candidate = Path(temp) / "site"
        assets = candidate / "assets" / version
        assets.mkdir(parents=True)
        for name, content in payloads.items():
            (assets / name).write_bytes(content)
        (candidate / "index.html").write_text(index, encoding="utf-8")
        candidate.rename(output)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new site directory inside an existing parent")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--source", type=Path, help="validated draft records for local exploration")
    mode.add_argument("--demo", action="store_true", help="synthetic web preview suitable for a public demo")
    args = parser.parse_args()
    try:
        data = build(args.output, args.source)
    except (CatalogError, OSError, TypeError, KeyError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{data['mode']} site · {len(data['providers'])} providers · {len(data['models'])} models · {args.output}")


if __name__ == "__main__":
    main()
