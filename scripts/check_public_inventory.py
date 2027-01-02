"""Compare saved public model lists with curation. Never contact a provider or use credentials."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path

from compare_catalog import audit_source, index, snapshot, unique_object

SOURCES = {
    "evren": ("https://api.ssyz.org.tr/api/v1/public/llm-stats", "models", "api_name"),
    "deepinfra": ("https://api.deepinfra.com/models/list", None, "model_name"),
    "openrouter": ("https://openrouter.ai/api/v1/models", "data", "id"),
    "nvidia": ("https://integrate.api.nvidia.com/v1/models", "data", "id"),
}
ROUTED_METERS = (("prompt", "input_tokens"), ("completion", "output_tokens"),
                 ("input_cache_read", "cache_read_tokens"), ("input_cache_write", "cache_write_tokens"),
                 ("input_cache_write_1h", "cache_write_tokens_1h"), ("image_token", "image_tokens"))


def token_rates(observation):
    """Keep conditional meters separate from the default text and cache write rates."""
    rates = {}
    for rate in observation["rates"]:
        meter = rate["meter"]
        if meter == "input_tokens" and rate.get("condition") == "Image tokens":
            meter = "image_tokens"
        elif meter == "cache_write_tokens" and rate.get("condition") == "1-hour retention":
            meter = "cache_write_tokens_1h"
        if meter in rates:
            raise ValueError(f"Ambiguous inventory meter: {meter}")
        rates[meter] = Decimal(rate["amount"]) / rate["per"]
    return rates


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


def _evren_fields(row, live, check):
    caps = row["capabilities"]
    limits = row.get("limits", {})
    check("online", live.get("is_online"), True)
    check("task", live["task"], "vision_chat" if caps.get("video_input") else "chat")
    for source, target in (("tools", "tools"), ("image_input", "vision"), ("video_input", "video_input"),
                           ("response_format", "structured_output"), ("thinking", "reasoning")):
        # This public endpoint omits some negative media flags. The account
        # inventory supplies them separately. Do not count them as checks.
        if source in ("image_input", "video_input") and source not in live["capabilities"] and not caps.get(target):
            continue
        check(source, live["capabilities"].get(source), caps.get(target, False))
    check("effort", live["capabilities"].get("reasoning_effort"), row["reasoning"].get("effortForwarded", False))
    check("context", live["context_length"], limits["context_tokens"])
    check("output", live["max_output_tokens"], limits["max_output_tokens"])


def _deepinfra_fields(row, live, check):
    caps = row["capabilities"]
    limits = row.get("limits", {})
    check("context", live["max_tokens"], limits["context_tokens"])
    if row.get("reasoning", {}).get("toggle"):
        check("toggle", "can-disable-reasoning" in live["tags"], True)
    for tag, key in (("tools", "tools"), ("structured-output", "structured_output"), ("reasoning", "reasoning")):
        if key in caps:
            check(key, tag in live["tags"], caps[key])


def _parallel_tools(row, params, endpoint_data, check, errors):
    # The gateway can retain the parameter after the last supporting
    # endpoint goes offline. Require both a count and a matching capture.
    parallel = False
    if "parallel_tool_calls" in params:
        count = row.get("routing", {}).get("parallelToolEndpoints")
        parallel = count > 0 if type(count) is int and count >= 0 else None
    check("parallel_tools", parallel, row["capabilities"].get("parallel_tools", False))
    if endpoint_data is not None:
        errors.extend(endpoint_issues(row, endpoint_data))
    elif "parallel_tool_calls" in params or row["capabilities"].get("parallel_tools"):
        errors.append("missing_endpoints")


def _openrouter_fields(row, live, endpoint_data, check, errors):
    caps = row["capabilities"]
    limits = row.get("limits", {})
    params = live["supported_parameters"]
    for feature in ("tools", "reasoning"):
        check(feature, feature in params, caps.get(feature, False))
    _parallel_tools(row, params, endpoint_data, check, errors)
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


def _routed_rates(prices, tier, rates, check):
    # OpenRouter overrides inherit omitted meters from the base quote.
    # An omitted base meter is unknown, even if an older quote priced it.
    effective = {**prices, **tier}
    for source, target in ROUTED_METERS:
        if target in rates or source in effective:
            value = effective.get(source)
            check(target, Decimal(value) if value is not None else None, rates.get(target))


def _weekday_windows(prices, observations, overrides, check):
    # Compare every weekday window with its scoped local observation.
    check("tiers", len(observations), 2)
    check("scopes", [obs.get("scope") for obs in observations],
          ["Off peak including weekends", "Weekdays 01–04 and 06–10 UTC"])
    check("windows", [(tier.get("utc_start"), tier.get("utc_end")) for tier in overrides],
          [(None, None), (0, 100), (100, 400), (400, 600), (600, 1000), (1000, 0)])
    weekdays = ["monday", "tuesday", "wednesday", "thursday", "friday"]
    for position, tier in enumerate(overrides):
        check("days", tier.get("utc_days"), weekdays if position else ["saturday", "sunday"])
        peak = position in (2, 4)
        if len(observations) == 2:
            rates = token_rates(observations[int(peak)])
            _routed_rates(prices, tier, rates, check)


def _routed_tiers(prices, observations, check, errors):
    overrides = prices.get("overrides", [])
    weekly = any("utc_days" in tier for tier in overrides)
    if weekly or any("utc_start" in tier for tier in overrides):
        if weekly:
            _weekday_windows(prices, observations, overrides, check)
        else:
            check("windows", [(tier.get("utc_start"), tier.get("utc_end")) for tier in overrides],
                  [(1500, 100), (100, 1500)])
            check("scopes", [obs.get("scope") for obs in observations],
                  ["Daily 15:00–01:00 UTC", "Daily 01:00–15:00 UTC"])
        # Check the headline as one quote, never as a mixture of time bands.
        headline = {target: Decimal(prices[source]) for source, target in ROUTED_METERS if source in prices}
        check("weekly_headline" if weekly else "daily_headline",
              headline in [token_rates(obs) for obs in observations], True)
        if any("min_prompt_tokens" in tier for tier in overrides):
            errors.append("cutoff")
        # Weekly windows have already been checked against two repeating bands.
        return [] if weekly else overrides
    check("tiers", len(observations), 1 + len(overrides))
    for previous, current, tier in zip(observations, observations[1:], overrides):
        limit = tier.get("min_prompt_tokens")
        if type(limit) is not int:
            errors.append("cutoff")
            continue
        check("cutoff", previous.get("max_input_tokens"), limit)
        check("start", current.get("min_input_tokens"), limit + 1)
    return [prices, *overrides]


def _deepinfra_tiers(prices, observations, check, errors):
    # The feed quotes undiscounted Standard plus independent multipliers.
    # Validate the whole current offer, including cached input, before display rounding.
    discount = Decimal(prices.get("discount") or 0)
    expected = {}
    if discount:
        expected["standard"] = 1 - discount
    for tier in ("priority", "flex"):
        factor = prices.get("rate_per_service_tier_" + tier)
        if factor is not None:
            expected[tier] = Decimal(factor) * (1 - discount)
    check("tiers", len(observations), 1 + len(expected))
    if observations:
        base = token_rates(observations[0])
        for observation in observations[1:]:
            scope = observation["scope"].lower().split()
            tier = scope[-1]
            factor = expected.pop(tier, None)
            if factor is None:
                errors.append("unexpected_tier")
                continue
            check(tier + "_promotion", "promotional" in scope, bool(discount))
            check(tier + "_rates", token_rates(observation),
                  {meter: value * factor for meter, value in base.items()})
        errors.extend("missing_" + tier for tier in expected)


def _deepinfra_rates(prices, rates, check):
    for side in ("input", "output"):
        check(side, Decimal(prices["cents_per_" + side + "_token"]) / 100, rates[side + "_tokens"])
    # The feed rounds the cached fraction to eight decimal places.
    # Compare fractions without rounding the USD quote or treating absence as free.
    cached = rates.get("cache_read_tokens")
    multiplier = prices.get("rate_per_input_token_cached")
    if rates["input_tokens"]:
        fraction = None if cached is None else (cached / rates["input_tokens"]).quantize(Decimal("1e-8"))
        check("cache_read_tokens", None if multiplier is None else Decimal(multiplier), fraction)
    elif multiplier is not None or cached is not None:
        check("cache_read_tokens", Decimal(0) if multiplier is not None else None, cached)


def _evren_rates(prices, rates, peak, check):
    check("unit", (prices["currency"], prices["unit"]), ("CR", "1M_tokens"))
    for source, target in (("input", "input_tokens"), ("cached_input", "cache_read_tokens"),
                           ("output", "output_tokens"), ("reasoning", "reasoning_tokens")):
        multiplier = prices["peak"]["multiplier"] if peak else 1
        check(target, Decimal(prices[source]) * multiplier / 1000000, rates[target])


def _review_prices(provider, prices, observations, check, errors):
    routed_tiers = []
    if provider == "openrouter":
        routed_tiers = _routed_tiers(prices, observations, check, errors)
    elif provider == "evren":
        check("tiers", len(observations), 2)
    elif provider == "deepinfra":
        _deepinfra_tiers(prices, observations, check, errors)
    for i, observation in enumerate(observations):
        check("currency", observation.get("unit"), "evren:CR" if provider == "evren" else "USD")
        for rate in observation["rates"]:
            check("quantity", rate.get("quantity_unit"), "tokens")
        rates = token_rates(observation)
        if provider == "evren":
            _evren_rates(prices, rates, i > 0, check)
        elif i < len(routed_tiers):
            _routed_rates(prices, routed_tiers[i], rates, check)
        elif provider == "deepinfra" and i == 0:
            _deepinfra_rates(prices, rates, check)


def review(provider, row, live, *, endpoint_data=None):
    """Return field names only. Missing facts cannot confirm an explicit negative."""
    errors = []
    checks = Counter()
    prices = live["pricing"]

    def check(field, actual, expected):
        checks[field] += 1
        if actual != expected or isinstance(actual, bool) != isinstance(expected, bool):
            errors.append(field)

    if provider == "evren":
        _evren_fields(row, live, check)
    elif provider == "openrouter":
        _openrouter_fields(row, live, endpoint_data, check, errors)
    elif provider == "deepinfra":
        _deepinfra_fields(row, live, check)
    else:
        raise ValueError("Unknown provider")
    observations = [item for item in row["price_observations"] if "superseded_by" not in item]
    _review_prices(provider, prices, observations, check, errors)
    return checks, errors


def routing_summary(active):
    """Count simultaneous support on each live upstream, never a union of parameters."""
    parameters = []
    for endpoint in active:
        params = endpoint.get("supported_parameters")
        context = endpoint.get("context_length")
        if (not isinstance(params, list) or not all(isinstance(p, str) for p in params)
                or type(context) is not int or context <= 0
                or type(endpoint.get("supports_implicit_caching")) is not bool):
            return None
        parameters.append(set(params))
    if not parameters:
        return None
    return {
        "activeEndpoints": len(active),
        "toolEndpoints": sum("tools" in p for p in parameters),
        "parallelToolEndpoints": sum({"tools", "parallel_tool_calls"} <= p for p in parameters),
        "structuredEndpoints": sum("structured_outputs" in p for p in parameters),
        "implicitEndpoints": sum(e["supports_implicit_caching"] for e in active),
        "minContext": min(e["context_length"] for e in active),
        "maxContext": max(e["context_length"] for e in active),
    }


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
    elif any(e.get("model_id", row["id"]) != row["id"] for e in active):
        issues.append("endpoint_identity")
    elif row["capabilities"].get("tools") and not any(
            isinstance(e.get("supported_parameters"), list) and "tools" in e["supported_parameters"] for e in active):
        issues.append("endpoint_tools")
    if "routing" in row or row["capabilities"].get("parallel_tools"):
        observed = routing_summary(active)
        recorded = {k: v for k, v in row.get("routing", {}).items() if k != "evidence_ref"}
        if (observed is None or observed != recorded
                or type(recorded.get("parallelToolEndpoints")) is not int
                or bool(observed["parallelToolEndpoints"]) != bool(row["capabilities"].get("parallel_tools"))):
            issues.append("endpoint_coverage")
    cache = row.get("cache", {})
    if cache.get("status") == "advertised":
        if cache.get("mode") == "endpoint_dependent":
            if (any(type(e.get("supports_implicit_caching")) is not bool for e in active)
                    or cache["activeEndpoints"] != len(active)
                    or cache["implicitEndpoints"] != sum(e.get("supports_implicit_caching") is True for e in active)):
                issues.append("implicit_caching")
        elif not all(e.get("supports_implicit_caching") is True for e in active):
            issues.append("implicit_caching")
    return issues


def reviewed_sunset(row, live):
    """Match the exact archived DeepInfra date and successor, without accepting private models."""
    stamp = live.get("deprecated")
    successor = live.get("replaced_by")
    if type(stamp) is not int or stamp <= 0:
        return False
    try:
        retirement = datetime.fromtimestamp(stamp, timezone.utc).date().isoformat()
    except (ValueError, OSError, OverflowError):
        return False
    return (row.get("status") == "deprecated" and "availability" in row.get("request_guidance", {})
            and not live.get("private") and retirement == row.get("retirement_date")
            and isinstance(successor, str) and bool(successor)
            and row.get("replacement") == {"provider": "deepinfra", "model": successor})


def detail_issues(provider, row, listing, detail):
    """Cross-check the per-ID response with the list and the exact local route."""
    if not isinstance(detail, dict):
        return ["detail_identity"]
    if provider == "deepinfra":
        if detail.get("model_name") != row["id"]:
            return ["detail_identity"]
        issues = []
        schemas = detail.get("schemas")
        sunset = reviewed_sunset(row, listing) and reviewed_sunset(row, detail)
        if (detail.get("public") is not True or detail.get("private")
                or ((detail.get("replaced_by") or detail.get("deprecated")) and not sunset)
                or any(detail.get(field) != listing.get(field) for field in ("deprecated", "replaced_by"))
                or detail.get("type") != "text-generation" or not isinstance(schemas, list)
                or not any(isinstance(s, dict) and s.get("key") == "openai-chat-completions" for s in schemas)):
            issues.append("detail_availability")
        # The list publishes the context size only. A null completion limit
        # on the individual card must never become a standalone maximum.
        limit = detail.get("max_output_tokens")
        if ("max_output_tokens" not in detail or (limit is not None and type(limit) is not int)
                or limit != row["limits"].get("max_output_tokens")):
            issues.append("detail_output")
        tags = detail.get("tags")
        if (not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags)
                or set(tags) - {"featured"} != set(listing["tags"]) - {"featured"}):
            issues.append("detail_tags")
        fields = ("max_tokens", "pricing")
    elif provider == "openrouter":
        if detail.get("id") != row["id"]:
            return ["detail_identity"]
        issues = []
        params = detail.get("supported_parameters")
        if (not isinstance(params, list) or not all(isinstance(p, str) for p in params)
                or set(listing["supported_parameters"]) != set(params)):
            issues.append("detail_parameters")
        fields = ("architecture", "context_length", "top_provider", "pricing", "reasoning",
                  "expiration_date", "endpoints")
    else:
        raise ValueError("Unknown detail source")
    return issues + ["detail_" + field for field in fields if detail.get(field) != listing.get(field)]


def listing_changes(previous, current):
    """Return exact identifiers, including aliases that need a separate review."""
    return {"added": sorted(current.keys() - previous.keys()), "removed": sorted(previous.keys() - current.keys())}


def inventory(root, folder, endpoints=None, *, include_drafts=False, previous=None, details=None,
              include_nvidia=False):
    records = {provider: capture(folder, provider) for provider in SOURCES
               if provider != "nvidia" or include_nvidia}
    selected = index(snapshot(root)["selection"])
    checks = Counter()
    errors = []
    unlisted = []
    sunsetting = []
    for _, provider, model, route, row in audit_source(root, include_all_evidence=True)[-1]:
        public = (provider, route, model) in selected
        if provider not in records or (not public and not include_drafts):
            continue
        checks[provider] += 1
        live = records[provider].get(model)
        if live is None:
            if public:
                errors.append([provider, model, "missing"])
            else:
                unlisted.append([provider, route, model])
            continue
        if provider == "nvidia":
            # The hosted NIM directory lists IDs, not capabilities or token prices.
            if live.get("object") != "model":
                errors.append([provider, model, "listing_type"])
            continue
        endpoint_data = None
        if provider == "openrouter" and endpoints is not None:
            url = f"https://openrouter.ai/api/v1/models/{model}/endpoints"
            try:
                endpoint_data = read_capture(endpoints, url)["data"]
            except FileNotFoundError:
                endpoint_data = None
            if endpoint_data is not None:
                checks["openrouter.endpoints"] += 1
        counts, issues = review(provider, row, live, endpoint_data=endpoint_data)
        if details is not None and provider in {"deepinfra", "openrouter"}:
            if provider == "deepinfra":
                detail = read_capture(details, f"https://api.deepinfra.com/models/{model}")
            else:
                detail = read_capture(details, f"https://openrouter.ai/api/v1/model/{model}")["data"]
            checks[provider + ".details"] += 1
            issues.extend(detail_issues(provider, row, live, detail))
        if provider == "deepinfra":
            if not public and reviewed_sunset(row, live):
                sunsetting.append([provider, route, model])
            elif (live.get("deprecated") or live.get("private") or live.get("replaced_by")
                  or row.get("status") == "deprecated"):
                issues.append("listing_availability")
        if provider == "openrouter":
            if endpoints is not None and endpoint_data is None and "missing_endpoints" not in issues:
                issues.append("missing_endpoints")
            if (live.get("expiration_date") or "/api/v1/chat/completions" not in live.get("endpoints", [])
                    or "text" not in live["architecture"]["input_modalities"]
                    or "text" not in live["architecture"].get("output_modalities", [])):
                issues.append("listing_availability")
        checks[provider + ".fields"] += sum(counts.values())
        errors.extend([provider, model, issue] for issue in issues)
    result = {"checks": checks, "mismatches": errors}
    if include_drafts:
        result["unlistedDrafts"] = sorted(unlisted)
        result["sunsettingDrafts"] = sorted(sunsetting)
    if previous is not None:
        result["listingChanges"] = {p: listing_changes(capture(previous, p), current) for p, current in records.items()}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("captures", type=Path)
    parser.add_argument("--endpoints", type=Path, help="OpenRouter endpoint captures, required for parallel tool checks")
    parser.add_argument("--details", type=Path, help="directory of exact DeepInfra and OpenRouter model captures")
    parser.add_argument("--include-nvidia", action="store_true", help="check hosted NIM IDs against the NVIDIA directory")
    parser.add_argument("--include-drafts", action="store_true", help="also check held records and report unlisted IDs")
    parser.add_argument("--previous", type=Path, help="earlier inventory captures for detecting new and removed IDs")
    args = parser.parse_args()
    result = inventory(args.source, args.captures, args.endpoints, include_drafts=args.include_drafts,
                       previous=args.previous, details=args.details, include_nvidia=args.include_nvidia)
    print(json.dumps(result, sort_keys=True))
    raise SystemExit(int(bool(result["mismatches"])))
