"""Validate draft catalog prices and report source changes before publication."""

import argparse
from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from ipaddress import ip_address
import json
from hashlib import sha256
from pathlib import Path
import re
import sys
import tomllib
from urllib.parse import urlsplit


DECIMAL = re.compile(r"[0-9]+(?:\.[0-9]+)?")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z")
DNS_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", re.IGNORECASE)
PROVIDER_ROUTE_ID = re.compile(r"[a-z0-9][a-z0-9-]{1,31}")
METHODS = {"provider_api", "published_documentation", "contract", "approved_manual"}
EVIDENCE_FIELDS = {"id", "provider", "appliesTo", "sourceUrl", "retrievedAt",
                   "effectiveFrom", "method", "sourceSha256", "reviewUrl", "metadataRoutes",
                   "streamingConformance", "toolRoundTrip"}
OBSERVATION_FIELDS = {"evidence_ref", "route", "unit", "scope", "starts_on", "ends_on", "effective_from",
                      "effective_until", "min_input_tokens", "max_input_tokens", "rates", "notes", "observation_only"}
RATE_FIELDS = {"meter", "amount", "per", "quantity_unit", "condition"}


class CatalogError(ValueError):
    pass


def require(condition, where, message):
    if not condition:
        raise CatalogError(f"{where}: {message}")


def text(value):
    return isinstance(value, str) and bool(value.strip()) and all(c.isprintable() for c in value)


def positive(value):
    return type(value) is int and value > 0


def unique_object(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return record


def read_record(root, path, parser):
    where = path.relative_to(root)
    require(path.is_file() and not path.is_symlink(), where, "Expected a regular file")
    try:
        record = parser(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise CatalogError(f"{where}: Could not parse the source record") from error
    require(isinstance(record, dict), where, "Expected a source record")
    return record


def directories(root, name):
    path = root / name
    require(path.is_dir() and not path.is_symlink(), name, "Expected an ordinary directory")
    return path


def parse_date(value, where, field, pattern, decode):
    require(isinstance(value, str) and pattern.fullmatch(value), where, f"Invalid {field}")
    try:
        return decode(value)
    except ValueError as error:
        raise CatalogError(f"{where}: Invalid {field}") from error


def limits(row, lower, upper, where, pattern, decode, inclusive):
    lo = row.get(lower)
    hi = row.get(upper)
    if lower in row:
        lo = parse_date(lo, where, lower, pattern, decode)
    if upper in row:
        hi = parse_date(hi, where, upper, pattern, decode)
    if lo is not None and hi is not None:
        require(lo < hi or (inclusive and lo == hi), where, f"Invalid {lower}/{upper} interval")
    return lo, hi


def utc(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def public_https(value):
    if not text(value) or any(ch.isspace() or ch == "\\" for ch in value):
        return False
    try:
        url = urlsplit(value)
        port = url.port
        host = url.hostname
        if url.scheme != "https" or not host or url.username is not None or url.password is not None or port == 0:
            return False
        if "%" in host:
            return False
        try:
            address = ip_address(host)
            return address.is_global and not address.is_multicast
        except ValueError:
            name = host.removesuffix(".").encode("idna").decode("ascii")
            labels = name.split(".")
            return (len(labels) > 1 and len(name) <= 253 and
                    all(DNS_LABEL.fullmatch(label) for label in labels) and labels[-1][0].isalpha() and
                    labels[-1] not in {"example", "internal", "invalid", "local", "localhost", "test"})
    except (UnicodeError, ValueError):
        return False


def read_evidence(root, known_models, known_routes):
    evidence = {}
    for path in sorted(directories(root, "evidence").glob("*.json")):
        where = path.relative_to(root)
        row = read_record(root, path, lambda raw: json.loads(raw, object_pairs_hook=unique_object))
        require(row.keys() <= EVIDENCE_FIELDS, where, "Unknown evidence field")
        provider, target = row.get("provider"), row.get("appliesTo")
        require(row.get("id") == path.stem, where, "Evidence ID must match its filename")
        require(text(provider) and text(target) and provider in known_models and
                (target == provider or target in known_models[provider]), where,
                "Evidence must identify an existing provider or its exact model")
        require(text(row.get("method")) and row["method"] in METHODS, where, "Invalid evidence method")
        if "metadataRoutes" in row:
            routes = row["metadataRoutes"]
            require(isinstance(routes, list) and routes and
                    all(text(route) and route in known_routes[provider] for route in routes) and
                    len(routes) == len(set(routes)), where, "Invalid serving routes for metadata evidence")
        source_url = row.get("sourceUrl")
        require(public_https(source_url) and "?" not in source_url, where,
                "Expected a public HTTPS source URL without a query")
        if "reviewUrl" in row:
            review_url = row["reviewUrl"]
            require(row["method"] == "published_documentation" and public_https(review_url), where,
                    "Expected a public documentation review URL")
            require(urlsplit(review_url)._replace(query="") == urlsplit(source_url), where,
                    "A review URL may only select a variant of the same source document")
        for field in ("retrievedAt", "effectiveFrom"):
            parse_date(row.get(field), where, field, UTC, utc)
        if "sourceSha256" in row:
            require(isinstance(row["sourceSha256"], str) and
                    re.fullmatch(r"[a-f0-9]{64}", row["sourceSha256"]), where, "Invalid source SHA-256")
        if "streamingConformance" in row:
            result = row["streamingConformance"]
            require(row["method"] == "contract" and target != provider and
                    len(row.get("metadataRoutes", [])) == 1 and isinstance(result, dict) and
                    set(result) - {"profileSha256"} == {
                        "outputCap", "terminal", "inputTokens", "outputTokens", "visibleTextEvidence", "reviewed"
                    } and
                    ((result["visibleTextEvidence"] == "not_retained" and "profileSha256" not in result) or
                     (isinstance(result.get("profileSha256"), str) and
                      re.fullmatch(r"[a-f0-9]{64}", result["profileSha256"]))) and
                    positive(result["outputCap"]) and result["outputCap"] <= 512 and
                    result["terminal"] in ("stop", "length") and positive(result["inputTokens"]) and
                    positive(result["outputTokens"]) and result["outputTokens"] <= result["outputCap"] and
                    result["visibleTextEvidence"] in ("observed", "not_retained") and result["reviewed"] is True,
                    where, "Expected a reviewed bounded text-stream conformance observation")
        if "toolRoundTrip" in row:
            result = row["toolRoundTrip"]
            require(row["method"] == "contract" and target != provider and
                    len(row.get("metadataRoutes", [])) == 1 and isinstance(result, dict) and
                    set(result) == {"outputCap", "toolCalls", "callTerminal", "resultTerminal",
                                    "callOutputTokens", "resultOutputTokens", "resultReplayed",
                                    "visibleTextEvidence", "reviewed", "profileSha256"} and
                    isinstance(result["profileSha256"], str) and
                    re.fullmatch(r"[a-f0-9]{64}", result["profileSha256"]) and
                    positive(result["outputCap"]) and result["outputCap"] <= 512 and
                    type(result["toolCalls"]) is int and result["toolCalls"] == 1 and
                    result["callTerminal"] == "tool_use" and result["resultTerminal"] == "stop" and
                    positive(result["callOutputTokens"]) and result["callOutputTokens"] <= result["outputCap"] and
                    positive(result["resultOutputTokens"]) and result["resultOutputTokens"] <= result["outputCap"] and
                    result["resultReplayed"] is True and result["visibleTextEvidence"] == "observed" and
                    result["reviewed"] is True,
                    where, "Expected a reviewed complete tool round trip with bounded output")
        evidence[path.stem] = row
    return evidence


def inspect_observation(row, evidence, provider, model, route, where, *, require_route_scope=False):
    require(isinstance(row, dict), where, "Expected a price observation table")
    require(row.keys() <= OBSERVATION_FIELDS, where, "Unknown price observation field")
    ref = row.get("evidence_ref")
    require(text(ref) and ref in evidence, where, "Missing referenced price evidence")
    source = evidence[ref]
    require(source["provider"] == provider and source["appliesTo"] in (provider, model), where,
            "Price evidence must match the provider and model")
    require(route in source.get("metadataRoutes", [] if require_route_scope else [route]), where,
            "Price evidence must match the serving route")
    require(row.get("route") == route and text(row.get("scope")), where, "Invalid price route or scope")
    held = row.get("observation_only", False)
    require(type(held) is bool, where, "observation_only must be a boolean")
    unit = row.get("unit")
    require(text(unit) and (re.fullmatch(r"[A-Z]{3}", unit) or
            re.fullmatch(re.escape(provider) + r":[A-Za-z][A-Za-z0-9_-]*", unit)), where,
            "Expected a currency or a credit unit scoped to the provider")
    require(unit == "USD" or held, where, "Non-USD observations require observation_only = true")
    notes = row.get("notes", [])
    require(isinstance(notes, list) and all(text(note) for note in notes), where, "Invalid price notes")
    instants = limits(row, "effective_from", "effective_until", where, UTC, utc, False)
    days = limits(row, "starts_on", "ends_on", where, DATE, date.fromisoformat, True)
    mn, mx = row.get("min_input_tokens"), row.get("max_input_tokens")
    for field in ("min_input_tokens", "max_input_tokens"):
        require(field not in row or positive(row[field]), where, f"Invalid {field}")
    require(mn is None or mx is None or mn <= mx, where, "Reversed input-token range")

    rates = row.get("rates")
    require(isinstance(rates, list) and rates, where, "Expected at least one rate")
    meters = {}
    for rate in rates:
        require(isinstance(rate, dict), where, "Expected a rate table")
        require(rate.keys() <= RATE_FIELDS, where, "Unknown price rate field")
        meter, amount = rate.get("meter"), rate.get("amount")
        condition = rate.get("condition", "")
        require(text(meter) and text(rate.get("quantity_unit")) and positive(rate.get("per")) and
                ("condition" not in rate or text(condition)), where, "Invalid rate meter, condition or denominator")
        require(isinstance(amount, str) and DECIMAL.fullmatch(amount), where,
                "Rate amount must be a non-negative decimal string")
        key = meter, condition
        require(key not in meters, where, "Duplicate rate meter and condition")
        whole, _, fraction = amount.partition(".")
        number = whole.lstrip("0") or "0"
        if digits := fraction.rstrip("0"):
            number += "." + digits
        meters[key] = {**rate, "amount": number}

    normalized = {**row, "rates": [meters[key] for key in sorted(meters)]}
    return normalized, (mn, mx), days, instants


def overlaps(left, right, inclusive):
    def before(upper, lower):
        return upper is not None and lower is not None and (upper < lower if inclusive else upper <= lower)
    return not (before(left[1], right[0]) or before(right[1], left[0]))


def effective_rates(observation):
    return {
        (rate["meter"], rate.get("condition", "")):
        (rate["quantity_unit"], Fraction(Decimal(rate["amount"])) / rate["per"])
        for rate in observation["rates"]
    }


def check_scope(rows, where):
    for left, right in combinations(rows, 2):
        a, a_context, a_days, a_instants = left
        b, b_context, b_days, b_instants = right
        require(a != b, where, "Duplicate price observation")
        if a.get("observation_only") or b.get("observation_only"):
            continue
        if not (overlaps(a_context, b_context, True) and overlaps(a_days, b_days, True) and
                overlaps(a_instants, b_instants, False)):
            continue
        a_rates, b_rates = effective_rates(a), effective_rates(b)
        if all(a_rates[meter] == b_rates[meter] for meter in a_rates.keys() & b_rates.keys()):
            continue
        # A calendar date without a timezone cannot order an exact UTC instant.
        if (any(a_days) or any(b_days)) and (any(a_instants) or any(b_instants)):
            raise CatalogError(f"{where}: Use comparable date bounds for conflicting rates in the same scope")
        raise CatalogError(f"{where}: Conflicting price intervals for the same meter and condition")


CAPABILITY_FIELDS = {
    "streaming", "tools", "parallel_tools", "vision", "audio_input",
    "structured_output", "reasoning", "prompt_cache", "video_input",
}
TOOL_METADATA_FIELDS = {"tools_status", "tools_source_ref", "tools_evidence_ref"}
REASONING_FIELDS = {"effortValues", "toggle", "budgetTokens"}
EDITORIAL_REASONING_FIELDS = {"effortAliases", "effortForwarded"}


def tool_calling_status(capabilities):
    """Describe the current claim for one route without inferring a negative from missing proof."""
    if "tools_evidence_ref" in capabilities:
        return "verified"
    documented = capabilities.get("status") == "documented" or "tools_source_ref" in capabilities
    tools = capabilities.get("tools")
    if tools is True:
        return "documented" if documented else "advertised"
    if tools is False and documented:
        return "unsupported"
    return "unverified"


def require_model_evidence(ref, evidence, provider, model, route, path, *, documented=False):
    fact = evidence.get(ref) if isinstance(ref, str) else None
    require(fact is not None and fact["provider"] == provider
            and fact["appliesTo"] in {provider, model}
            and route in fact.get("metadataRoutes", []), path,
            "Expected evidence for this serving route and model")
    if documented:
        require(fact["method"] in {"published_documentation", "contract"}, path,
                "Documented controls require the serving API contract")


def serving_profile_sha256(provider, route, model):
    """Bind a conformance observation to its reviewed recipient and wire settings."""
    destination = provider if route == "default" else next(
        item for item in provider["routes"] if item["id"] == route
    )
    overrides = next((item for item in provider.get("model_overrides", [])
                      if item.get("model") == model), None)
    facts = {
        "provider": provider["id"], "route": route, "model": model,
        "provider_defaults": {key: provider.get(key) for key in ("protocol", "preset", "compat")},
        "recipient": {key: destination.get(key) for key in ("base_url", "auth", "protocol", "preset", "compat")},
        "model_override": overrides,
    }
    return sha256(json.dumps(facts, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def validate_model_metadata(source, evidence, provider, model, route, path, provider_record=None):
    capabilities = source.get("capabilities")
    reasoning = source.get("reasoning")
    cache = source.get("cache")
    lifecycle_ref = source.get("lifecycle_evidence_ref")
    lifecycle_fields = {"status", "retires_at", "replacement"} & source.keys()
    if lifecycle_fields or lifecycle_ref is not None:
        require(bool(lifecycle_fields), path, "Lifecycle evidence needs an explicit lifecycle fact")
        require_model_evidence(lifecycle_ref, evidence, provider, model, route, path, documented=True)
    require(all(isinstance(table, dict) for table in (capabilities, reasoning, cache)),
            path, "Record capabilities, reasoning and cache for every deployment")
    require(set(capabilities) <= CAPABILITY_FIELDS | TOOL_METADATA_FIELDS | {"status", "evidence_ref", "streaming_evidence_ref"}, path,
            "Unknown capabilities field")
    status = capabilities.get("status")
    flags = {key: capabilities[key] for key in CAPABILITY_FIELDS & capabilities.keys()}
    require(isinstance(status, str) and status in {"documented", "advertised", "unverified"} and
            all(type(value) is bool for value in flags.values()), path,
            "Use capability booleans and an explicit source status")
    capability_ref = capabilities.get("evidence_ref")
    reasoning_ref = source.get("reasoning_evidence_ref")
    if status == "unverified":
        require(not flags and capability_ref is None, path, "Unverified capabilities must omit flags")
    else:
        require(bool(flags), path, "Recorded capabilities need at least one flag")
        if capability_ref is None:
            require(set(flags) == {"reasoning"}, path, "Capability flags need serving API evidence")
            capability_ref = reasoning_ref
        require_model_evidence(capability_ref, evidence, provider, model, route, path,
                               documented=status == "documented")

    streaming_ref = capabilities.get("streaming_evidence_ref")
    if "streaming_evidence_ref" in capabilities:
        require(status in {"advertised", "documented"} and capabilities.get("streaming") is True, path,
                "A separately qualified stream requires a source profile and streaming support")
        require_model_evidence(streaming_ref, evidence, provider, model, route, path,
                               documented=True)
        stream = evidence[streaming_ref]
        require(stream["appliesTo"] == model and stream["metadataRoutes"] == [route]
                and stream["method"] == "contract" and streaming_ref != capability_ref
                and "streamingConformance" in stream, path,
                "A separately qualified stream requires exact model and route conformance evidence")
        receipt = stream["streamingConformance"]
        if receipt["visibleTextEvidence"] == "observed":
            require(provider_record is not None and
                    receipt.get("profileSha256") == serving_profile_sha256(provider_record, route, model),
                    path, "The text stream must qualify the current recipient and request profile")

    if "tools_source_ref" in capabilities:
        require("tools" in flags, path, "A tool documentation source needs an explicit tools claim")
        require_model_evidence(capabilities["tools_source_ref"], evidence, provider, model, route, path,
                               documented=True)
    if "tools_status" in capabilities:
        require(capabilities["tools_status"] == tool_calling_status(capabilities), path,
                "Tool status must agree with the serving claim and exact round-trip evidence")

    tools_ref = capabilities.get("tools_evidence_ref")
    if "tools_evidence_ref" in capabilities:
        require(status in {"advertised", "documented"} and capabilities.get("tools") is True, path,
                "A separately qualified tool round trip requires a source profile and tool support")
        require_model_evidence(tools_ref, evidence, provider, model, route, path, documented=True)
        require(streaming_ref is not None and
                evidence[streaming_ref]["streamingConformance"]["visibleTextEvidence"] == "observed",
                path, "A streaming tool round trip requires current text-stream qualification")
        tools = evidence[tools_ref]
        require(tools["appliesTo"] == model and tools["metadataRoutes"] == [route] and
                tools["method"] == "contract" and tools_ref != capability_ref and "toolRoundTrip" in tools,
                path, "A separately qualified tool requires exact model and route round-trip evidence")
        require(provider_record is not None and tools["toolRoundTrip"]["profileSha256"] == serving_profile_sha256(provider_record, route, model),
                path, "The tool round trip must qualify the current recipient and request profile")

    require(set(reasoning) <= REASONING_FIELDS | EDITORIAL_REASONING_FIELDS | {"status"},
            path, "Unknown reasoning field")
    reason_status = reasoning.get("status")
    controls = REASONING_FIELDS & reasoning.keys()
    require(isinstance(reason_status, str) and
            reason_status in {"documented", "advertised", "unverified", "unsupported", "no_effort_control"},
            path, "Use an explicit reasoning status")
    forwarded = reasoning.get("effortForwarded", False)
    if "effortForwarded" in reasoning:
        require(forwarded is True and reason_status == "advertised" and "effortValues" not in reasoning,
                path, "Forwarded levels cannot claim a fixed list")
    if reason_status == "unverified":
        require(not controls and reasoning_ref is None and "effortAliases" not in reasoning,
                path, "Unverified reasoning must omit controls")
    else:
        require_model_evidence(reasoning_ref, evidence, provider, model, route, path,
                               documented=reason_status == "documented")
        if reason_status in {"documented", "advertised", "no_effort_control"}:
            require(capabilities.get("reasoning") is True, path, "Reasoning evidence requires a true capability")
        if reason_status == "documented":
            require(status == "documented" and bool(controls), path,
                    "Documented reasoning needs a documented capability and explicit control")
        elif reason_status in {"unsupported", "no_effort_control"}:
            require(not controls, path, "An unavailable reasoning control must be omitted")
            if reason_status == "unsupported":
                require(capabilities.get("reasoning") is False, path, "Unsupported reasoning needs a false capability")
        if "effortValues" in controls:
            values = reasoning["effortValues"]
            require(isinstance(values, list) and 1 <= len(values) <= 16 and
                    all(text(value) and len(value.encode("utf-8")) <= 32 for value in values) and
                    len(set(values)) == len(values), path, "Use distinct exact API effort values")
        if "effortAliases" in reasoning:
            aliases = reasoning["effortAliases"]
            values = reasoning.get("effortValues", [])
            require(isinstance(aliases, dict) and 1 <= len(aliases) <= 16 and
                    all(text(alias) and len(alias.encode("utf-8")) <= 32 and
                        alias not in values and ((forwarded and text(target) and len(target.encode("utf-8")) <= 32
                                                  and target not in aliases) or target in values)
                        for alias, target in aliases.items()),
                    path, "Each effort alias must target a distinct published wire value")
        if "toggle" in controls:
            require(reasoning["toggle"] is True, path, "A published thinking toggle must be supported")
        if "budgetTokens" in controls:
            budget = reasoning["budgetTokens"]
            require(isinstance(budget, dict) and "min" in budget and set(budget) <= {"min", "max"} and
                    type(budget["min"]) is int and 0 <= budget["min"] <= 2**53 - 1 and
                    ("max" not in budget or (positive(budget["max"]) and budget["min"] <= budget["max"])),
                    path, "Use a valid reasoning token budget range")

    require(set(cache) <= {"mode", "evidence_ref"}, path, "Unknown cache field")
    mode = cache.get("mode")
    require(isinstance(mode, str) and
            mode in {"unverified", "unsupported", "automatic", "explicit", "automatic_and_explicit"},
            path, "Use an explicit prompt cache mode")
    if mode == "unverified":
        require("evidence_ref" not in cache, path, "Unverified cache must omit an evidence reference")
    else:
        require_model_evidence(cache.get("evidence_ref"), evidence, provider, model, route, path,
                               documented=True)
        require(capabilities.get("prompt_cache") is (mode != "unsupported"), path,
                "Cache mode must agree with the prompt_cache capability")


def audit_source(root, *, include_all_evidence=False, validate_metadata=True):
    require(root.is_dir() and not root.is_symlink(), "source root", "Expected an ordinary directory")
    providers = {}
    provider_records = {}
    for path in sorted(directories(root, "providers").glob("*.toml")):
        source = read_record(root, path, tomllib.loads)
        routes = source.get("routes", [])
        require(source.get("id") == path.stem and PROVIDER_ROUTE_ID.fullmatch(path.stem) and
                isinstance(routes, list) and all(isinstance(route, dict) and
                isinstance(route.get("id"), str) and PROVIDER_ROUTE_ID.fullmatch(route["id"]) for route in routes),
                path.relative_to(root), "Invalid provider ID or routes")
        names = {route["id"] for route in routes}
        require(len(names) == len(routes) and "default" not in names, path.relative_to(root),
                "Duplicate route ID or explicit use of the implicit default route")
        providers[path.stem] = {"default", *names}
        provider_records[path.stem] = source
    known_models = {provider: set() for provider in providers}
    deployments = set()
    files = []
    for directory in sorted(directories(root, "models").iterdir()):
        provider = directory.name
        require(directory.is_dir() and not directory.is_symlink() and provider in providers,
                directory.relative_to(root), "Expected a model directory for an existing provider")
        for path in sorted(directory.glob("*.toml")):
            source = read_record(root, path, tomllib.loads)
            model, route = source.get("id"), source.get("route", "default")
            where = path.relative_to(root)
            require(text(model), where, "Missing model ID")
            require(text(route) and route in providers[provider], where, "Unknown model route")
            deployment = (provider, route, model)
            require(deployment not in deployments, where, "Duplicate model ID within this route")
            deployments.add(deployment)
            known_models[provider].add(model)
            files.append((where, provider, model, route, source))
    evidence = read_evidence(root, known_models, providers)
    model_routes = defaultdict(set)
    for _, provider, model, route, _ in files:
        model_routes[provider, model].add(route)
    groups = defaultdict(list)
    for path, provider, model, route, source in files:
        if validate_metadata:
            validate_model_metadata(source, evidence, provider, model, route, path, provider_records[provider])
        observations = source.get("price_observations", [])
        require(isinstance(observations, list), path, "Expected an array of price observations")
        scopes = defaultdict(list)
        for index, row in enumerate(observations, start=1):
            observation = inspect_observation(row, evidence, provider, model, route, f"{path} observation {index}",
                                              require_route_scope=len(model_routes[provider, model]) > 1)
            clean = observation[0]
            key = (provider, model, route, clean["scope"], clean["unit"])
            scopes[key].append(observation)
        for key, rows in scopes.items():
            check_scope(rows, path)
            groups[key] = sorted((row[0] for row in rows), key=lambda row: json.dumps(row, sort_keys=True))

    summary = {
        "providers": len(providers), "models": len(files), "evidence": len(evidence),
        "pricedModels": len({key[:3] for key in groups}),
        "observations": sum(len(rows) for rows in groups.values()),
        "observationOnly": sum(row.get("observation_only", False) for rows in groups.values() for row in rows),
    }
    referenced = {row["evidence_ref"] for rows in groups.values() for row in rows}
    selected_evidence = evidence if include_all_evidence else {ref: evidence[ref] for ref in referenced}
    return summary, groups, selected_evidence, provider_records, files


def audit(root, *, validate_metadata=True):
    summary, groups, evidence, _providers, _models = audit_source(root, validate_metadata=validate_metadata)
    return summary, groups, evidence


def compare(before, after):
    changes = []
    for key in sorted(before.keys() | after.keys()):
        previous, current = before.get(key, []), after.get(key, [])
        if previous == current:
            continue
        identity = dict(zip(("provider", "model", "route", "scope", "unit"), key))
        changes.append({**identity, "before": previous, "after": current})
    return changes


def compare_evidence(before, after):
    return [
        {"id": key, "before": before.get(key), "after": after.get(key)}
        for key in sorted(before.keys() | after.keys()) if before.get(key) != after.get(key)
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--against", type=Path, help="Compare with a previous source tree")
    args = parser.parse_args()
    try:
        summary, current, evidence = audit(args.source)
        result = {"summary": summary}
        if args.against:
            try:
                _, before, previous_evidence = audit(args.against, validate_metadata=False)
            except CatalogError as error:
                result["baseline"] = {"status": "invalid", "detail": str(error)}
            else:
                result["baseline"] = {"status": "valid"}
                result["changes"] = compare(before, current)
                result["evidenceChanges"] = compare_evidence(previous_evidence, evidence)
        print(json.dumps(result, indent=2))
    except CatalogError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
