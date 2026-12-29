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
                      "effective_until", "min_input_tokens", "max_input_tokens", "rates", "notes", "observation_only",
                      "superseded_by"}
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
FEATURE_SOURCE_FIELDS = {"streaming", "parallel_tools", "vision", "audio_input", "video_input",
                         "structured_output", "prompt_cache"}
TOOL_METADATA_FIELDS = {"tools_status", "tools_source_ref", "tools_evidence_ref"}
REASONING_FIELDS = {"effortValues", "toggle", "budgetTokens"}
EDITORIAL_REASONING_FIELDS = {
    "effortAliases", "effortForwarded", "effortRange", "mandatory", "defaultEnabled",
    "defaultEffort", "supportsTokenBudget", "persistent", "defaultBudgetTokens", "toggleEffortValues",
    "effortBudgetExclusive",
}
CONTEXT_LABEL = re.compile(r"[1-9][0-9]*(?:\.[0-9]+)?[KM]")
CACHE_DETAILS = {"minPromptTokens", "explicitTtlSeconds", "defaultExplicitTtlSeconds",
                 "minExplicitTtlSeconds", "automaticRequiresOptIn", "automaticTtlSeconds", "defaultAutomaticTtlSeconds"}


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


def missing_controls(capabilities, reasoning, cache):
    """Request guidance is independent of support and never closes a capability gap."""
    missing = [key for key, value in (("toolCalling", tool_calling_status(capabilities)),
                                      ("reasoningControls", reasoning["status"]),
                                      ("cacheMode", cache["mode"])) if value == "unverified"]
    if cache["mode"] == "prefix_matching":
        missing.append("cacheMode")
    if reasoning["status"] == "advertised" and not any(reasoning.get(field) for field in (
            "effortValues", "effortRange", "toggle", "effortForwarded", "supportsTokenBudget", "budgetTokens")):
        missing.append("reasoningControls")
    return missing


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


ROUTING_COUNTS = {"toolEndpoints", "parallelToolEndpoints", "structuredEndpoints", "implicitEndpoints"}
ROUTING_FIELDS = ROUTING_COUNTS | {"activeEndpoints", "minContext", "maxContext", "evidence_ref"}


def validate_routing(source, evidence, provider, model, route, path):
    report = source["routing"]
    require(provider == "openrouter" and route == "default" and isinstance(report, dict)
            and set(report) == ROUTING_FIELDS and positive(report["activeEndpoints"])
            and all(type(report[k]) is int and 0 <= report[k] <= report["activeEndpoints"] for k in ROUTING_COUNTS)
            and report["parallelToolEndpoints"] <= report["toolEndpoints"]
            and positive(report["minContext"]) and positive(report["maxContext"])
            and report["minContext"] <= report["maxContext"] <= source.get("limits", {}).get("context_tokens", 0),
            path, "Invalid active endpoint coverage")
    for name, count in (("tools", "toolEndpoints"), ("parallel_tools", "parallelToolEndpoints"),
                        ("structured_output", "structuredEndpoints")):
        require(bool(source["capabilities"].get(name)) == bool(report[count]), path,
                "Endpoint coverage must agree with the advertised feature")
    cache = source["cache"]
    if cache.get("status") == "advertised":
        require((cache["mode"] == "automatic" and report["implicitEndpoints"] == report["activeEndpoints"])
                or (cache["mode"] == "endpoint_dependent"
                    and all(cache[k] == report[k] for k in ("activeEndpoints", "implicitEndpoints"))),
                path, "Endpoint coverage contradicts the cache observation")
    ref = report["evidence_ref"]
    require_model_evidence(ref, evidence, provider, model, route, path)
    record = evidence[ref]
    require(record["method"] == "provider_api" and record.get("sourceSha256")
            and record["appliesTo"] == model and record["metadataRoutes"] == [route]
            and record["sourceUrl"] == f"https://openrouter.ai/api/v1/models/{model}/endpoints",
            path, "Use the exact hashed endpoint listing for this deployment")


def validate_model_metadata(source, evidence, provider, model, route, path, provider_record=None):
    capabilities = source.get("capabilities")
    reasoning = source.get("reasoning")
    cache = source.get("cache")
    lifecycle_ref = source.get("lifecycle_evidence_ref")
    lifecycle_fields = {"status", "retires_at", "retirement_date", "replacement"} & source.keys()
    if lifecycle_fields or lifecycle_ref is not None:
        require(bool(lifecycle_fields), path, "Lifecycle evidence needs an explicit lifecycle fact")
        require_model_evidence(lifecycle_ref, evidence, provider, model, route, path, documented=True)
        if "retirement_date" in source:
            announced = source["retirement_date"]
            require(source.get("status") == "deprecated" and "retires_at" not in source
                    and evidence[lifecycle_ref]["appliesTo"] == model
                    and text(announced) and DATE.fullmatch(announced), path,
                    "Use an exact model's published retirement date without an assumed cutoff time")
            try:
                date.fromisoformat(announced)
            except ValueError as exc:
                raise CatalogError(f"{path}: Invalid retirement date") from exc
    require(all(isinstance(table, dict) for table in (capabilities, reasoning, cache)),
            path, "Record capabilities, reasoning and cache for every deployment")
    require(set(capabilities) <= CAPABILITY_FIELDS | TOOL_METADATA_FIELDS | {
            "status", "evidence_ref", "streaming_evidence_ref", "feature_sources"}, path,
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

    require(flags.get("parallel_tools") is not True or flags.get("tools") is True, path,
            "Parallel tool calls require tool support on the same route")
    # Specific feature references inherit the capability record's evidence standard.
    if "feature_sources" in capabilities:
        sources = capabilities["feature_sources"]
        require(isinstance(sources, dict) and sources and set(sources) <= FEATURE_SOURCE_FIELDS & flags.keys(),
                path, "Feature references must name declared capabilities")
        for ref in sources.values():
            require_model_evidence(ref, evidence, provider, model, route, path, documented=status == "documented")

    # A streaming API reference can describe the feature without qualifying a stream.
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

    require(set(reasoning) <= REASONING_FIELDS | EDITORIAL_REASONING_FIELDS | {"status", "effort_evidence_ref"},
            path, "Unknown reasoning field")
    reason_status = reasoning.get("status")
    if "effort_evidence_ref" in reasoning:
        ref = reasoning["effort_evidence_ref"]
        require(reason_status == "documented" and "effortValues" in reasoning, path,
                "An effort citation requires documented effort levels")
        require_model_evidence(ref, evidence, provider, model, route, path, documented=True)
        require(evidence[ref]["appliesTo"] == model and evidence[ref]["metadataRoutes"] == [route],
                path, "Use the exact deployment's documented effort values")
    controls = REASONING_FIELDS & reasoning.keys()
    require(isinstance(reason_status, str) and
            reason_status in {"documented", "advertised", "unverified", "unsupported", "no_effort_control", "no_reasoning_parameter"},
            path, "Use an explicit reasoning status")
    forwarded = reasoning.get("effortForwarded", False)
    if "effortForwarded" in reasoning:
        require(forwarded is True and reason_status == "advertised" and "effortValues" not in reasoning,
                path, "Forwarded levels cannot claim a fixed list")
    details = EDITORIAL_REASONING_FIELDS & reasoning.keys()
    if reason_status in {"unsupported", "unverified", "no_reasoning_parameter"}:
        require(not details, path, "Reasoning settings need positive support")
    if reason_status == "no_effort_control":
        require(not details.intersection({"effortRange", "effortForwarded", "defaultEffort"}),
                path, "No effort selection can be offered here")
    for key in ("mandatory", "defaultEnabled", "supportsTokenBudget", "persistent"):
        if key in reasoning:
            require(type(reasoning[key]) is bool, path, f"Expected boolean {key}")
    if reason_status == "unverified":
        require(not controls and reasoning_ref is None,
                path, "Unverified reasoning must omit controls")
    else:
        require_model_evidence(reasoning_ref, evidence, provider, model, route, path,
                               documented=reason_status == "documented")
        if reason_status in {"documented", "advertised", "no_effort_control"}:
            require(capabilities.get("reasoning") is True, path, "Reasoning evidence requires a true capability")
        if reason_status == "no_reasoning_parameter":
            record = evidence[reasoning_ref]
            require(not controls and "reasoning" not in capabilities and status == "advertised"
                    and record["method"] == "provider_api" and record.get("sourceSha256")
                    and record["appliesTo"] == model and record["metadataRoutes"] == [route],
                    path, "A missing reasoning parameter needs an exact inventory without a capability claim")
        elif reason_status == "documented":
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
        if reasoning.get("mandatory"):
            require(reasoning.get("defaultEnabled") is not False and "toggle" not in controls
                    and "none" not in reasoning.get("effortValues", []), path,
                    "Mandatory reasoning cannot be disabled")
        if "defaultEffort" in reasoning:
            require(reasoning["defaultEffort"] in reasoning.get("effortValues", []), path,
                    "Default effort must be a listed effort")
            if reasoning["defaultEffort"] == "none":
                require(reasoning.get("defaultEnabled") is not True, path, "Conflicting reasoning defaults")
        if "effortRange" in reasoning:
            levels = reasoning["effortRange"]
            require(isinstance(levels, dict) and set(levels) == {"min", "max"}
                    and type(levels["min"]) is int and positive(levels["max"])
                    and 0 <= levels["min"] < levels["max"] and not forwarded,
                    path, "Use an increasing integer effort range")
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
        if "toggleEffortValues" in reasoning:
            allowed = reasoning["toggleEffortValues"]
            require("toggle" in controls and isinstance(allowed, list) and allowed
                    and all(text(level) for level in allowed) and len(allowed) == len(set(allowed))
                    and set(allowed) < set(reasoning.get("effortValues", [])), path,
                    "Conditional thinking controls require a subset of the listed efforts")
        if "budgetTokens" in controls:
            budget = reasoning["budgetTokens"]
            require(isinstance(budget, dict) and "min" in budget and set(budget) <= {"min", "max"} and
                    type(budget["min"]) is int and 0 <= budget["min"] <= 2**53 - 1 and
                    ("max" not in budget or (positive(budget["max"]) and budget["min"] <= budget["max"])),
                    path, "Use a valid reasoning token budget range")

            require(reasoning.get("supportsTokenBudget") is not False, path, "Contradictory budget support")
        if "defaultBudgetTokens" in reasoning:
            value = reasoning["defaultBudgetTokens"]
            budget = reasoning.get("budgetTokens")
            require(budget is not None and type(value) is int and
                    budget["min"] <= value <= budget.get("max", 2**53 - 1),
                    path, "Default reasoning budget must fit its bounds")
        if "effortBudgetExclusive" in reasoning:
            require(reasoning["effortBudgetExclusive"] is True and "effortValues" in controls
                    and "budgetTokens" in controls, path, "Exclusive settings need both effort and a token budget")

    limits = source.get("limits", {})
    require(isinstance(limits, dict), path, "Expected limits to be a table")
    if {"setup_max_output_tokens", "setup_output_evidence_ref"}.intersection(limits):
        cap = limits.get("setup_max_output_tokens")
        maximum = limits.get("max_output_tokens")
        require(positive(cap) and positive(maximum) and cap < maximum <= 2**53 - 1
                and limits.get("output_evidence_ref") != limits.get("setup_output_evidence_ref"),
                path, "A retained setup ceiling must be lower than the new provider maximum")
        for field in ("setup_output_evidence_ref", "output_evidence_ref"):
            ref = limits.get(field)
            require_model_evidence(ref, evidence, provider, model, route, path)
            require(evidence[ref]["appliesTo"] == model and evidence[ref]["metadataRoutes"] == [route],
                    path, "Both ceilings need exact model and route evidence")
    if "default_output_tokens" in limits:
        require(limits.get("output_bound") == "remaining_context" and positive(limits.get("context_tokens"))
                and positive(limits["default_output_tokens"])
                and limits["default_output_tokens"] <= limits["context_tokens"],
                path, "A default output budget must fit the documented shared context")
    if "default_visible_output_tokens" in limits:
        value = limits["default_visible_output_tokens"]
        require(positive(value) and positive(limits.get("context_tokens")) and value <= limits["context_tokens"]
                and not {"output_bound", "max_output_tokens", "output_label", "output_by_thinking"}.intersection(limits),
                path, "A visible answer default must fit the window and cannot supply a maximum")
        require_model_evidence(limits.get("output_evidence_ref"), evidence, provider, model, route, path,
                               documented=True)
    if "output_bound" in limits:
        # A shared budget remains meaningful when only an approximate context size is published.
        window = limits.get("context_label")
        shorthand = isinstance(window, str) and CONTEXT_LABEL.fullmatch(window)
        require(limits["output_bound"] == "remaining_context"
                and (positive(limits.get("context_tokens")) or (shorthand and "context_tokens" not in limits))
                and not {"output_label", "max_output_tokens", "output_by_thinking"}.intersection(limits),
                path, "A shared output bound needs a context window and no standalone maximum")
        require_model_evidence(limits.get("output_evidence_ref"), evidence, provider, model, route, path,
                               documented=True)
    for field in ("output_by_thinking", "output_labels_by_thinking"):
        if field not in limits:
            continue
        values = limits[field]
        other_limits = {"output_by_thinking", "output_labels_by_thinking", "output_bound",
                        "default_visible_output_tokens", "output_label", "max_output_tokens"} - {field}
        require(isinstance(values, dict) and set(values) == {"enabled", "disabled"}
                and not other_limits.intersection(limits)
                and reasoning.get("toggle") is True, path, "Expected separate output limits for both thinking modes")
        if field == "output_labels_by_thinking":
            require(all(isinstance(v, str) and CONTEXT_LABEL.fullmatch(v) for v in values.values()),
                    path, "Expected two shorthand output limits")
        else:
            require(all(positive(value) and value <= 2**53 - 1 for value in values.values()),
                    path, "Expected separate output limits for both thinking modes")
        require_model_evidence(limits.get("output_evidence_ref"), evidence, provider, model, route, path,
                               documented=True)

    counts = {"implicitEndpoints", "activeEndpoints"}
    require(set(cache) <= {"mode", "evidence_ref", "implicit_example_ref", "status"} | CACHE_DETAILS | counts,
            path, "Unknown cache field")
    mode = cache.get("mode")
    require(isinstance(mode, str) and
            mode in {"unverified", "unsupported", "automatic", "explicit", "automatic_and_explicit",
                     "endpoint_dependent", "prefix_matching"},
            path, "Use an explicit prompt cache mode")
    if "implicit_example_ref" in cache:
        ref = cache["implicit_example_ref"]
        require_model_evidence(ref, evidence, provider, model, route, path, documented=True)
        example = evidence[ref]
        require(mode == "prefix_matching" and example["method"] == "published_documentation"
                and example["appliesTo"] == model and example["metadataRoutes"] == [route]
                and example.get("sourceSha256"), path,
                "A prefix hit example requires hashed documentation for this exact deployment")
    if counts.intersection(cache) or mode == "endpoint_dependent":
        require(mode == "endpoint_dependent" and cache.get("status") == "advertised"
                and all(positive(cache.get(name)) for name in counts)
                and cache["implicitEndpoints"] < cache["activeEndpoints"]
                and "prompt_cache" not in capabilities, path,
                "Partial automatic caching needs a proper subset of active endpoints and no blanket claim")
    if CACHE_DETAILS.intersection(cache):
        require("status" not in cache and mode in {"automatic", "explicit", "automatic_and_explicit"},
                path, "Cache settings need documented support")
        if "minPromptTokens" in cache:
            require(positive(cache["minPromptTokens"]), path, "Use a positive cache threshold")
        if "minExplicitTtlSeconds" in cache:
            require(mode in {"explicit", "automatic_and_explicit"} and positive(cache["minExplicitTtlSeconds"])
                    and not {"explicitTtlSeconds", "defaultExplicitTtlSeconds"}.intersection(cache),
                    path, "A minimum retention period cannot set selectable cache durations")
        if "automaticRequiresOptIn" in cache:
            require(mode in {"automatic", "automatic_and_explicit"} and cache["automaticRequiresOptIn"] is True,
                    path, "Automatic cache opt-in requires automatic caching")
        for key, default_key, modes in (
                ("explicitTtlSeconds", "defaultExplicitTtlSeconds", {"explicit", "automatic_and_explicit"}),
                ("automaticTtlSeconds", "defaultAutomaticTtlSeconds", {"automatic"})):
            if key not in cache and default_key not in cache:
                continue
            options = cache.get(key)
            default = cache.get(default_key)
            require(mode in modes and isinstance(options, list)
                    and 1 <= len(options) <= 16 and all(positive(value) for value in options)
                    and len(options) == len(set(options)) and positive(default) and default in options,
                    path, "Use distinct cache durations for the selected mode including the default")
    if "status" in cache:
        # An inventory flag describes the serving endpoints at capture time.
        # It can never assert a negative, an explicit control or a wire capability.
        require(cache["status"] == "advertised" and status == "advertised"
                and (mode == "endpoint_dependent" or (mode == "automatic" and capabilities.get("prompt_cache") is True)),
                path, "Invalid reported cache mode")
        ref = cache.get("evidence_ref")
        require_model_evidence(ref, evidence, provider, model, route, path)
        record = evidence[ref]
        require(record["method"] == "provider_api" and record.get("sourceSha256")
                and record["appliesTo"] == model and record["metadataRoutes"] == [route], path,
                "Reported caching needs an exact, hashed endpoint inventory")
    elif mode == "unverified":
        require("evidence_ref" not in cache, path, "Unverified cache must omit an evidence reference")
    else:
        require_model_evidence(cache.get("evidence_ref"), evidence, provider, model, route, path,
                               documented=True)
        require(capabilities.get("prompt_cache") is (mode != "unsupported"), path,
                "Cache mode must agree with the prompt_cache capability")
    if "billing_basis" in source:
        basis = source["billing_basis"]
        require(isinstance(basis, dict) and set(basis) - {"note", "usage_evidence_ref"} == {"kind", "evidence_ref"}
                and not source.get("price_observations") and route == "default"
                and (provider, basis.get("kind")) in (("alibaba", "plan_credits"), ("nvidia", "developer_access")),
                path, "Expected a supported non-metered billing description without token price observations")
        ref = basis["evidence_ref"]
        require_model_evidence(ref, evidence, provider, model, route, path, documented=True)
        require(evidence[ref]["method"] == "published_documentation" and evidence[ref].get("sourceSha256")
                and evidence[ref]["metadataRoutes"] == [route], path,
                "Billing terms need hashed provider documentation scoped to the serving route")
        if "note" in basis:
            require(text(basis["note"]) and len(basis["note"]) <= 320
                    and evidence[ref]["appliesTo"] == model, path,
                    "A model billing note requires a short description and exact model evidence")
        if "usage_evidence_ref" in basis:
            usage = basis["usage_evidence_ref"]
            require_model_evidence(usage, evidence, provider, model, route, path, documented=True)
            require(basis["kind"] == "plan_credits" and usage != ref and evidence[usage].get("sourceSha256")
                    and evidence[usage]["method"] == "published_documentation"
                    and evidence[usage]["metadataRoutes"] == [route], path,
                    "Token Plan usage restrictions need a separate hashed policy for this route")
    if "routing" in source:
        validate_routing(source, evidence, provider, model, route, path)
    if "request_guidance" in source:
        guidance = source["request_guidance"]
        require(isinstance(guidance, dict) and guidance
                and (set(guidance) == {"availability"}
                     or set(guidance) <= {"access", "outputBudget", "structuredOutput",
                                          *missing_controls(capabilities, reasoning, cache)}), path,
                "Review request guidance when a control becomes available")
        for field, item in guidance.items():
            require(isinstance(item, dict) and set(item) == {"note", "evidence_ref"}
                    and text(item["note"]) and len(item["note"]) <= 320, path,
                    "Request guidance needs a short note and a serving reference")
            ref = item["evidence_ref"]
            require_model_evidence(ref, evidence, provider, model, route, path)
            record = evidence[ref]
            if field == "outputBudget":
                require(limits.get("output_bound") == "remaining_context" and record.get("sourceSha256")
                        and record["method"] == "published_documentation" and record["metadataRoutes"] == [route],
                        path, "Shared output advice requires a shared window and hashed route documentation")
            if field == "structuredOutput":
                require(capabilities.get("structured_output") is True and capabilities.get("streaming") is True
                        and record["method"] == "published_documentation", path,
                        "Streaming restrictions require documented structured output and streaming")
            if field in {"availability", "access", "structuredOutput"}:
                require(record.get("sourceSha256") and record["appliesTo"] == model
                        and record["metadataRoutes"] == [route], path,
                        "Request restrictions require a hashed reference to this exact deployment")
            require(record["method"] == "published_documentation"
                    or (record["method"] == "provider_api" and record.get("sourceSha256")
                        and record["appliesTo"] == model and record["metadataRoutes"] == [route]),
                    path, "Cite the serving documentation or an exact hashed endpoint listing")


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
            # Sparse authoring records contain only sourced claims. Keep the
            # historical audit vocabulary for comparisons with signed snapshots.
            caps = source.setdefault("capabilities", {"status": "unverified"})
            if isinstance(caps, dict) and "tools" not in caps:
                caps.setdefault("tools_status", "unverified")
            source.setdefault("reasoning", {"status": "unverified"})
            source.setdefault("cache", {"mode": "unverified"})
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
        # Routed quotes can change without a published effective time. Only
        # another, later observation on this deployment may supersede one.
        for row in observations:
            if "superseded_by" in row:
                ref = row["superseded_by"]
                require(row.get("observation_only") and text(ref) and any(
                    other["evidence_ref"] == ref and other["unit"] == row["unit"]
                    and other.get("observation_only") for other in observations
                ) and utc(evidence[ref]["retrievedAt"]) > utc(evidence[row["evidence_ref"]]["retrievedAt"]),
                        path, "Expected a later inspection-only quote on the same deployment")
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
