"""Compare public inventory captures to selected curation. Never contact a provider or use credentials."""
import argparse
from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path

from compare_catalog import audit_source, index, snapshot, unique_object

SOURCES = {
    "evren": ("https://api.ssyz.org.tr/api/v1/public/llm-stats", "models", "api_name"),
    "deepinfra": ("https://api.deepinfra.com/models/list", None, "model_name"),
    "openrouter": ("https://openrouter.ai/api/v1/models", "data", "id"),
}


def capture(folder, provider):
    url, key, field = SOURCES[provider]
    with (folder / sha256(url.encode()).hexdigest()).open("rb") as stream:
        data = stream.read(32 * 1024 * 1024 + 1)
    if len(data) > 32 * 1024 * 1024:
        raise ValueError("Capture too large")
    data = json.loads(data, parse_float=Decimal, object_pairs_hook=unique_object)
    return index(data if key is None else data[key], lambda row: row[field])


def review(provider, row, live):
    """Return field names only. Missing facts cannot confirm an explicit negative."""
    errors = []
    checks = Counter()

    def check(field, actual, expected):
        checks[field] += 1
        if actual != expected or isinstance(actual, bool) != isinstance(expected, bool):
            errors.append(field)

    caps = row["capabilities"]
    limits = row.get("limits", {})
    if provider == "evren":
        check("task", live["task"], "vision_chat" if caps.get("video_input") else "chat")
        for source, target in (("tools", "tools"), ("image_input", "vision"), ("video_input", "video_input"),
                               ("response_format", "structured_output"), ("thinking", "reasoning")):
            # This public endpoint omits some negative media flags. The account
            # inventory supplies them separately. Do not count them as checks.
            if source in live["capabilities"] or caps.get(target) is not False:
                check(source, live["capabilities"].get(source), caps.get(target, False))
        check("effort", live["capabilities"].get("reasoning_effort"), row["reasoning"].get("effortForwarded", False))
        check("context", live["context_length"], limits["context_tokens"])
        check("output", live["max_output_tokens"], limits["max_output_tokens"])
    elif provider == "openrouter":
        params = live["supported_parameters"]
        for feature in ("tools", "reasoning"):
            check(feature, feature in params, caps.get(feature, False))
        check("structured_output", "structured_outputs" in params, caps.get("structured_output", False))
        for feature, modality in (("vision", "image"), ("audio_input", "audio"), ("video_input", "video")):
            check(feature, modality in live["architecture"]["input_modalities"], caps.get(feature, False))
        check("context", live["context_length"], limits["context_tokens"])
        check("output", live["top_provider"]["max_completion_tokens"], limits["max_output_tokens"])
    elif provider == "deepinfra":
        check("context", live["max_tokens"], limits["context_tokens"])
        for tag, key in (("tools", "tools"), ("structured-output", "structured_output"), ("reasoning", "reasoning")):
            if key in caps:
                check(key, tag in live["tags"], caps[key])
    else:
        raise ValueError("Unknown provider")

    prices = live["pricing"]
    observations = row["price_observations"]
    overrides = prices.get("overrides", [])
    if provider == "openrouter" and any("utc_days" in tier for tier in overrides):
        # Compare every weekday window with its scoped local observation.
        check("tiers", len(observations), 2)
        check("windows", [(tier.get("utc_start"), tier.get("utc_end")) for tier in overrides],
              [(None, None), (0, 100), (100, 400), (400, 600), (600, 1000), (1000, 0)])
        weekdays = ["monday", "tuesday", "wednesday", "thursday", "friday"]
        for position, tier in enumerate(overrides):
            check("days", tier["utc_days"], weekdays if position else ["saturday", "sunday"])
            peak = position in (2, 4)
            if len(observations) == 2:
                rates = {r["meter"]: Decimal(r["amount"]) / r["per"] for r in observations[int(peak)]["rates"]}
                for source, target in (("prompt", "input_tokens"), ("completion", "output_tokens"),
                                       ("input_cache_read", "cache_read_tokens")):
                    check(target, Decimal(tier[source]), rates[target])
        overrides = []
    elif provider == "openrouter":
        check("tiers", len(observations), 1 + len(overrides))
        for previous, current, tier in zip(observations, observations[1:], overrides):
            limit = tier["min_prompt_tokens"]
            check("cutoff", previous.get("max_input_tokens"), limit)
            check("start", current.get("min_input_tokens"), limit + 1)
    if provider == "evren":
        check("tiers", len(observations), 2)
    for i, observation in enumerate(observations):
        check("currency", observation.get("unit"), "evren:CR" if provider == "evren" else "USD")
        for rate in observation["rates"]:
            check("quantity", rate.get("quantity_unit"), "tokens")
        rates = {r["meter"]: Decimal(r["amount"]) / r["per"] for r in observation["rates"]}
        if provider == "evren":
            check("unit", (prices["currency"], prices["unit"]), ("CR", "1M_tokens"))
            for source, target in (("input", "input_tokens"), ("cached_input", "cache_read_tokens"),
                                   ("output", "output_tokens"), ("reasoning", "reasoning_tokens")):
                multiplier = prices["peak"]["multiplier"] if i else 1
                check(target, Decimal(prices[source]) * multiplier / 1000000, rates[target])
        elif provider == "openrouter" and i <= len(overrides):
            tier = prices if i == 0 else overrides[i-1]
            for source, target in (("prompt", "input_tokens"), ("completion", "output_tokens"),
                                   ("input_cache_read", "cache_read_tokens"), ("input_cache_write", "cache_write_tokens")):
                if target in rates:
                    check(target, Decimal(tier[source]), rates[target])
        elif provider == "deepinfra" and i == 0:
            for side in ("input", "output"):
                check(side, Decimal(prices["cents_per_" + side + "_token"]) / 100, rates[side + "_tokens"])
    return checks, errors


def inventory(root, folder):
    records = {provider: capture(folder, provider) for provider in SOURCES}
    selected = index(snapshot(root)["selection"])
    checks = Counter()
    errors = []
    for _, provider, model, route, row in audit_source(root, include_all_evidence=True)[-1]:
        if provider not in records or (provider, route, model) not in selected:
            continue
        checks[provider] += 1
        live = records[provider].get(model)
        if live is None:
            errors.append([provider, model, "missing"])
            continue
        counts, issues = review(provider, row, live)
        checks[provider + ".fields"] += sum(counts.values())
        errors.extend([provider, model, issue] for issue in issues)
    return {"checks": checks, "mismatches": errors}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("captures", type=Path)
    args = parser.parse_args()
    result = inventory(args.source, args.captures)
    print(json.dumps(result, sort_keys=True))
    raise SystemExit(int(bool(result["mismatches"])))
