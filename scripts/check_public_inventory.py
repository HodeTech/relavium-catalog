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


def read_capture(folder, url):
    with (folder / sha256(url.encode()).hexdigest()).open("rb") as stream:
        data = stream.read(32 * 1024 * 1024 + 1)
    if len(data) > 32 * 1024 * 1024:
        raise ValueError("Capture too large")
    return json.loads(data, parse_float=Decimal, object_pairs_hook=unique_object)


def capture(folder, provider):
    url, key, field = SOURCES[provider]
    data = read_capture(folder, url)
    return index(data if key is None else data[key], lambda row: row[field])


def review(provider, row, live):
    """Return field names only. Missing facts cannot confirm an explicit negative."""
    errors = []
    checks = Counter()
    prices = live["pricing"]

    def check(field, actual, expected):
        checks[field] += 1
        if actual != expected or isinstance(actual, bool) != isinstance(expected, bool):
            errors.append(field)

    def check_routed_rates(tier, rates):
        # OpenRouter overrides inherit omitted meters from the base quote.
        # An omitted base meter is unknown, even if an older quote priced it.
        effective = {**prices, **tier}
        for source, target in (("prompt", "input_tokens"), ("completion", "output_tokens"),
                               ("input_cache_read", "cache_read_tokens"), ("input_cache_write", "cache_write_tokens")):
            if target in rates or source in effective:
                value = effective.get(source)
                check(target, Decimal(value) if value is not None else None, rates.get(target))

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
        check("parallel_tools", "parallel_tool_calls" in params, caps.get("parallel_tools", False))
        reported, local = live.get("reasoning") or {}, row.get("reasoning", {})
        # An omitted list means no selector. JSON null means all gateway levels.
        if local.get("status") == "no_reasoning_parameter" and (
                reported or {"include_reasoning", "reasoning_effort"} & set(params)):
            errors.append("reasoning_parameter")
        levels = reported.get("supported_efforts", [])
        check("efforts", sorted(levels) if levels is not None else None, sorted(local.get("effortValues", [])))
        for source, target in (("mandatory", "mandatory"), ("default_enabled", "defaultEnabled"),
                               ("default_effort", "defaultEffort"), ("supports_max_tokens", "supportsTokenBudget"),
                               ("persistent", "persistent")):
            if source in reported or target in local:
                check(source, reported.get(source), local.get(target))
        check("structured_output", "structured_outputs" in params, caps.get("structured_output", False))
        for feature, modality in (("vision", "image"), ("audio_input", "audio"), ("video_input", "video")):
            check(feature, modality in live["architecture"]["input_modalities"], caps.get(feature, False))
        check("context", live["context_length"], limits["context_tokens"])
        check("output", live["top_provider"]["max_completion_tokens"], limits["max_output_tokens"])
    elif provider == "deepinfra":
        check("context", live["max_tokens"], limits["context_tokens"])
        if row.get("reasoning", {}).get("toggle"):
            check("toggle", "can-disable-reasoning" in live["tags"], True)
        for tag, key in (("tools", "tools"), ("structured-output", "structured_output"), ("reasoning", "reasoning")):
            if key in caps:
                check(key, tag in live["tags"], caps[key])
    else:
        raise ValueError("Unknown provider")

    observations = [item for item in row["price_observations"] if "superseded_by" not in item]
    overrides = prices.get("overrides", [])
    if provider == "openrouter" and any("utc_days" in tier for tier in overrides):
        # Compare every weekday window with its scoped local observation.
        check("tiers", len(observations), 2)
        check("windows", [(tier.get("utc_start"), tier.get("utc_end")) for tier in overrides],
              [(None, None), (0, 100), (100, 400), (400, 600), (600, 1000), (1000, 0)])
        weekdays = ["monday", "tuesday", "wednesday", "thursday", "friday"]
        for position, tier in enumerate(overrides):
            check("days", tier.get("utc_days"), weekdays if position else ["saturday", "sunday"])
            peak = position in (2, 4)
            if len(observations) == 2:
                rates = {r["meter"]: Decimal(r["amount"]) / r["per"] for r in observations[int(peak)]["rates"]}
                check_routed_rates(tier, rates)
        overrides = []
    elif provider == "openrouter":
        check("tiers", len(observations), 1 + len(overrides))
        for previous, current, tier in zip(observations, observations[1:], overrides):
            limit = tier.get("min_prompt_tokens")
            if type(limit) is not int:
                errors.append("cutoff")
                continue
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
            check_routed_rates(tier, rates)
        elif provider == "deepinfra" and i == 0:
            for side in ("input", "output"):
                check(side, Decimal(prices["cents_per_" + side + "_token"]) / 100, rates[side + "_tokens"])
    return checks, errors


def endpoint_issues(row, data):
    """Check only the exact routed offer. One healthy upstream cannot speak for all cache modes."""
    if data.get("id") != row["id"]:
        return ["endpoint_identity"]
    endpoints = data.get("endpoints")
    if not isinstance(endpoints, list) or not endpoints or not all(isinstance(e, dict) for e in endpoints):
        return ["missing_endpoints"]
    issues = []
    active = [e for e in endpoints if type(e.get("status")) is int and e["status"] == 0]
    if not active:
        issues.append("endpoint_status")
    elif row["capabilities"].get("tools") and not any(
            isinstance(e.get("supported_parameters"), list) and "tools" in e["supported_parameters"] for e in active):
        issues.append("endpoint_tools")
    if row.get("cache", {}).get("status") == "advertised" and not all(
            e.get("supports_implicit_caching") is True for e in endpoints):
        issues.append("implicit_caching")
    return issues


def inventory(root, folder, endpoints=None):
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
        if provider == "deepinfra" and (live.get("deprecated") or live.get("private") or live.get("replaced_by")):
            issues.append("listing_availability")
        if provider == "openrouter":
            if live.get("expiration_date") or "/api/v1/chat/completions" not in live.get("endpoints", []):
                issues.append("listing_availability")
            if endpoints is not None:
                url = f"https://openrouter.ai/api/v1/models/{model}/endpoints"
                checks["openrouter.endpoints"] += 1
                issues.extend(endpoint_issues(row, read_capture(endpoints, url)["data"]))
        checks[provider + ".fields"] += sum(counts.values())
        errors.extend([provider, model, issue] for issue in issues)
    return {"checks": checks, "mismatches": errors}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("captures", type=Path)
    parser.add_argument("--endpoints", type=Path, help="directory of per-model OpenRouter endpoint captures")
    args = parser.parse_args()
    result = inventory(args.source, args.captures, args.endpoints)
    print(json.dumps(result, sort_keys=True))
    raise SystemExit(int(bool(result["mismatches"])))
