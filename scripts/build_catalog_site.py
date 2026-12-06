"""Build the browser projection of a catalog without producing signed artifacts."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import shutil
import tempfile
import tomllib

from catalog_prices import CatalogError, audit, public_https, read_record

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ("index.html", "styles.css", "app.js", "catalog.js")
SOURCE_FIELDS = ("sourceUrl", "retrievedAt", "effectiveFrom", "method")
LIMIT_FIELDS = ("context_tokens", "max_output_tokens")
MAX_SAFE_INTEGER = 9_007_199_254_740_991


def project_draft(source):
    summary, groups, evidence = audit(source)
    prices = defaultdict(list)
    for (provider, model, _route, _scope, _unit), observations in groups.items():
        prices[provider, model].extend(observations)

    providers, models = [], []
    for path in sorted((source / "providers").glob("*.toml")):
        entry = read_record(source, path, tomllib.loads)
        docs = entry.get("links", {}).get("docs")
        providers.append({
            "id": entry["id"],
            "name": entry["name"],
            "docs": docs if public_https(docs) else None,
            "routes": [
                {"id": "default", "protocol": entry["protocol"]},
                *({"id": route["id"], "protocol": route["protocol"]} for route in entry.get("routes", [])),
            ],
        })
    for path in sorted((source / "models").glob("*/*.toml")):
        entry = read_record(source, path, tomllib.loads)
        provider = path.parent.name
        limits = {}
        for field in LIMIT_FIELDS:
            value = entry.get("limits", {}).get(field)
            if type(value) is int and 0 < value <= MAX_SAFE_INTEGER:
                limits[field] = value
        models.append({
            "provider": provider,
            "id": entry["id"],
            "name": entry["name"],
            "kind": entry["kind"],
            "route": entry.get("route", "default"),
            "limits": limits,
            "prices": prices[provider, entry["id"]],
        })

    if (len(providers), len(models)) != (summary["providers"], summary["models"]):
        raise CatalogError("Catalog site: Source records changed during the build")
    sources = {key: {field: row[field] for field in SOURCE_FIELDS if field in row}
               for key, row in evidence.items()}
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
            prices.append(observation)
        limits = {"context_tokens": context, "max_output_tokens": output} if context is not None else {}
        models.append({"provider": provider, "id": model, "name": name, "kind": "chat",
                       "route": "default", "limits": limits, "prices": prices})
    return {"schema": 1, "mode": "demo", "providers": providers, "models": models, "sources": sources}


def build(output, source=None):
    if output.exists() or output.is_symlink():
        raise CatalogError("Catalog site: Choose a new output directory")
    data = project_demo() if source is None else project_draft(source)
    # Assemble the candidate on the target volume before making it visible.
    with tempfile.TemporaryDirectory(prefix=".catalog-site-", dir=output.parent) as temp:
        candidate = Path(temp) / "site"
        candidate.mkdir()
        for asset in ASSETS:
            shutil.copyfile(ROOT / "site" / asset, candidate / asset)
        (candidate / "catalog.json").write_text(
            json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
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
