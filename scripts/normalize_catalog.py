"""Compile audited editorial files to a candidate for the pinned runtime validator."""

import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys

from catalog_prices import CAPABILITY_FIELDS, REASONING_FIELDS, tool_calling_status, CatalogError, audit_source, require, utc


WIRE_RATE_UNITS = {
    "input_tokens": (1_000_000, "tokens"),
    "output_tokens": (1_000_000, "tokens"),
    "cache_read_tokens": (1_000_000, "tokens"),
    "cache_write_tokens": (1_000_000, "tokens"),
    "reasoning_tokens": (1_000_000, "tokens"),
    "output_images": (1, "images"),
    "output_audio_seconds": (1, "seconds"),
    "output_video_seconds": (1, "seconds"),
    "requests": (1, "requests"),
}
WIRE_EVIDENCE_TIMES = ("retrievedAt", "effectiveFrom")
WIRE_DECIMAL_PLACES = 12
WIRE_DECIMAL_SCALE = 10**WIRE_DECIMAL_PLACES
WIRE_SAFE_INTEGER = 2**53 - 1
EDITORIAL_LIMITS = {"context_label", "output_label", "context_evidence_ref", "output_evidence_ref",
                    "output_by_thinking", "output_labels_by_thinking", "output_bound",
                    "default_output_tokens", "default_visible_output_tokens",
                    "setup_max_output_tokens", "setup_output_evidence_ref"}


def streaming_qualified(raw, evidence):
    ref = raw["capabilities"].get("streaming_evidence_ref")
    return ref is not None and evidence[ref]["streamingConformance"]["visibleTextEvidence"] == "observed"


def model_for_wire(raw, evidence):
    editorial = {"price_observations", "billing_basis", "request_guidance", "limits",
                 "capabilities", "reasoning", "cache", "routing",
                 "reasoning_evidence_ref", "lifecycle_evidence_ref", "retirement_date"}
    model = {key: value for key, value in raw.items() if key not in editorial}
    limits = {key: value for key, value in raw.get("limits", {}).items() if key not in EDITORIAL_LIMITS}
    if "setup_max_output_tokens" in raw.get("limits", {}):
        limits["max_output_tokens"] = raw["limits"]["setup_max_output_tokens"]
    if limits:
        model["limits"] = limits
    capabilities = raw["capabilities"]
    # Interactive chat may attempt an undeclared standard feature. Preserve
    # explicit restrictions even on inventory records without a paid probe.
    flags = {name: False for name in ("tools", "streaming") if capabilities.get(name) is False}
    if capabilities["status"] == "documented":
        flags = {key: value for key, value in capabilities.items()
                 if key in CAPABILITY_FIELDS and key not in {"streaming", "video_input"}}
        # Prefix-hit semantics do not specify how a caller enables caching.
        if raw.get("cache", {}).get("mode") == "prefix_matching":
            flags.pop("prompt_cache", None)
        if capabilities.get("streaming") is False:
            flags["streaming"] = False
    # A documented streaming API is a metadata fact. Relavium interprets a
    # positive streaming flag as runtime eligibility, which requires distinct
    # conformance evidence for the exact deployment.
    if streaming_qualified(raw, evidence):
        flags["streaming"] = True
    if "tools_source_ref" in capabilities:
        flags["tools"] = capabilities["tools"]
    if "tools_evidence_ref" in capabilities:
        flags["tools"] = True
    if flags:
        model["capabilities"] = flags
    if raw["reasoning"]["status"] == "documented":
        model["reasoning"] = {key: value for key, value in raw["reasoning"].items() if key in REASONING_FIELDS}
        if "toggleEffortValues" in raw["reasoning"]:
            # V1 cannot restrict a toggle to particular effort levels.
            model["reasoning"].pop("toggle", None)
        if raw["reasoning"].get("effortBudgetExclusive"):
            # V1 cannot express mutually exclusive controls. Offer the named levels.
            model["reasoning"].pop("budgetTokens", None)
    return model


def wire_timestamp(value):
    instant = utc(value)
    if instant.microsecond % 1000:
        return None
    precision = "milliseconds" if instant.microsecond else "seconds"
    return instant.isoformat(timespec=precision).removesuffix("+00:00") + "Z"


def period_rows(rows, evidence):
    periods = defaultdict(list)
    for row in rows:
        source = evidence[row["evidence_ref"]]
        candidate_from = row.get("effective_from") or source["effectiveFrom"]
        candidate_until = row.get("effective_until")
        start = wire_timestamp(candidate_from)
        end = wire_timestamp(candidate_until) if candidate_until is not None else None
        if start is None or (candidate_until is not None and end is None) or any(
                field in source and wire_timestamp(source[field]) is None for field in WIRE_EVIDENCE_TIMES):
            return {}, "timestamp_precision"
        if end is not None and utc(start) >= utc(end):
            return {}, "invalid_effective_period"
        periods[(start, end)].append(row)
    return periods, None


def wire_rates(tier):
    rates = []
    for rate in sorted(tier["rates"], key=lambda row: row["meter"]):
        meter = rate["meter"]
        denominator, unit = WIRE_RATE_UNITS[meter]
        if rate["quantity_unit"] != unit:
            return [], "incompatible_quantity_unit"
        # Preserve the exact rate while expressing it in the wire meter's denominator.
        scaled = Fraction(Decimal(rate["amount"])) * Fraction(denominator * WIRE_DECIMAL_SCALE, rate["per"])
        if scaled.denominator != 1:
            return [], "rate_precision"
        whole, fraction = divmod(scaled.numerator, WIRE_DECIMAL_SCALE)
        trailing = f"{fraction:0{WIRE_DECIMAL_PLACES}d}".rstrip("0")
        coefficient = scaled.numerator // 10**(WIRE_DECIMAL_PLACES - len(trailing))
        if coefficient.bit_length() > 256:
            return [], "rate_range"
        amount = f"{whole}.{trailing}" if trailing else str(whole)
        rates.append({"meter": meter, "amount": amount, "per": denominator, "quantityUnit": unit})
    return rates, None


def rate_series(rows):
    sorted_rows = sorted(rows, key=lambda row: row.get("min_input_tokens", 0))
    tiers = []
    next_boundary = 0
    meters = None
    for row in sorted_rows:
        beginning = row.get("min_input_tokens", 0)
        end = row.get("max_input_tokens")
        if beginning > WIRE_SAFE_INTEGER or (end is not None and end >= WIRE_SAFE_INTEGER):
            return [], "context_threshold_range"
        if beginning != next_boundary:
            return [], "incomplete_context_tiers"
        rates, hold = wire_rates(row)
        if hold:
            return [], hold
        current_meters = {rate["meter"] for rate in rates}
        if len(current_meters) != len(rates) or (meters is not None and meters != current_meters):
            return [], "inconsistent_meter_vector"
        meters = current_meters
        tiers.append((beginning, rates))
        next_boundary = None if end is None else end + 1
    if next_boundary is not None or len(tiers) > 17:
        return [], "incomplete_context_tiers"
    return tiers, None


def normalize_prices(provider, route, model, groups, evidence):
    usable = [(scope, rows) for scope, unit, rows in groups
              if unit == "USD" and all(not row.get("observation_only", False) for row in rows)]
    if not usable:
        return [], "observation_only"
    if len(usable) != 1:
        return [], "multiple_invoice_scopes"
    _, rows = usable[0]
    if any("starts_on" in row or "ends_on" in row for row in rows):
        return [], "calendar_dates_need_qualification"
    if any("condition" in rate or rate["meter"] not in WIRE_RATE_UNITS
           for row in rows for rate in row["rates"]):
        return [], "unqualified_billing_condition"
    periods, hold = period_rows(rows, evidence)
    if hold:
        return [], hold
    published = []
    previous_end = None
    for index, ((start, end), tiers) in enumerate(sorted(periods.items(), key=lambda item: utc(item[0][0]))):
        if index and (previous_end is None or utc(start) < utc(previous_end)):
            return [], "overlapping_effective_periods"
        previous_end = end
        references = sorted({tier["evidence_ref"] for tier in tiers})
        if len(references) != 1:
            return [], "multiple_evidence_sources_for_period"
        prices, hold = rate_series(tiers)
        if hold:
            return [], hold
        record = {
            "provider": provider, "route": route, "model": model, "unit": "USD", "scale": 8,
            "effectiveFrom": start, "rates": prices[0][1], "evidenceRef": references[0],
            "contextTiers": [{"minInputTokens": lower, "rates": rates} for lower, rates in prices[1:]],
        }
        if end is not None:
            record["effectiveUntil"] = end
        published.append(record)
    return published, None


def wire_evidence(editorial_evidence, ref, deployment, *, tool_round_trip=False):
    evidence_id = ("tool-round-trip-" + sha256(deployment.encode()).hexdigest()
                   if tool_round_trip else
                   "deployment-" + sha256((ref + "\0" + deployment).encode()).hexdigest())
    source = {key: value for key, value in editorial_evidence[ref].items()
              if key not in {"reviewUrl", "metadataRoutes", "streamingConformance", "toolRoundTrip"}}
    for field in WIRE_EVIDENCE_TIMES:
        timestamp = wire_timestamp(source[field])
        require(timestamp is not None, ref, f"{field} cannot be represented at millisecond precision")
        source[field] = timestamp
    return {**source, "id": evidence_id, "appliesTo": deployment}


def normalize(root, channel, epoch, sequence):
    require(channel in {"stable", "staging"}, "generation", "Use a supported channel")
    require(all(type(value) is int and 0 < value <= WIRE_SAFE_INTEGER for value in (epoch, sequence)),
            "generation", "Use positive safe integers for epoch and sequence")
    _, observations, editorial_evidence, definitions, models = audit_source(root, include_all_evidence=True)
    model_groups = defaultdict(list)
    for (provider, model, route, scope, unit), rows in observations.items():
        model_groups[(provider, route, model)].append((scope, unit, rows))

    providers = {provider: {**record, "models": []} for provider, record in definitions.items()}
    signed_evidence = {}
    evidence_aliases = {}
    prices = []
    held = []
    missing_limits = []
    reasoning_evidence = {}
    metadata_coverage = {table: Counter() for table in ("capabilities", "reasoning", "cache")}
    metadata_evidence = {}
    deployment_inventory = []

    def record_evidence(ref, deployment, *, tool_round_trip=False):
        entry = wire_evidence(editorial_evidence, ref, deployment, tool_round_trip=tool_round_trip)
        evidence_id = entry["id"]
        signed_evidence[evidence_id] = entry
        evidence_aliases[evidence_id] = ref
        return evidence_id

    for path, provider, model, route, row in models:
        wire_model = model_for_wire(row, editorial_evidence)
        providers[provider]["models"].append(wire_model)
        identity = (provider, route, model)
        deployment = "/".join(identity)
        reasoning_ref = row.get("reasoning_evidence_ref")
        if reasoning_ref is not None and row["reasoning"]["status"] == "documented":
            reasoning_evidence[deployment] = record_evidence(reasoning_ref, deployment)
        effort_ref = row["reasoning"].get("effort_evidence_ref")
        if effort_ref is not None:
            record_evidence(effort_ref, deployment)
        if row["capabilities"]["status"] == "documented":
            record_evidence(row["capabilities"].get("evidence_ref", reasoning_ref), deployment)
            for ref in dict.fromkeys(row["capabilities"].get("feature_sources", {}).values()):
                record_evidence(ref, deployment)
        streaming_ref = row["capabilities"].get("streaming_evidence_ref")
        if streaming_ref is not None:
            record_evidence(streaming_ref, deployment)
        tools_source = row["capabilities"].get("tools_source_ref")
        if tools_source is not None:
            record_evidence(tools_source, deployment)
        tools_ref = row["capabilities"].get("tools_evidence_ref")
        if tools_ref is not None:
            record_evidence(tools_ref, deployment, tool_round_trip=True)
        cache_ref = row["cache"].get("evidence_ref")
        if cache_ref is not None:
            record_evidence(cache_ref, deployment)
        cache_example = row["cache"].get("implicit_example_ref")
        if cache_example is not None:
            record_evidence(cache_example, deployment)
        billing_ref = row.get("billing_basis", {}).get("evidence_ref")
        if billing_ref is not None:
            record_evidence(billing_ref, deployment)
        usage_ref = row.get("billing_basis", {}).get("usage_evidence_ref")
        if usage_ref is not None:
            record_evidence(usage_ref, deployment)
        lifecycle_ref = row.get("lifecycle_evidence_ref")
        if lifecycle_ref is not None:
            record_evidence(lifecycle_ref, deployment)
        for table, field in (("capabilities", "status"), ("reasoning", "status"), ("cache", "mode")):
            metadata_coverage[table][row[table][field]] += 1
        metadata_evidence[deployment] = {
            table: ref
            for table, ref in (("capabilities", row["capabilities"].get("evidence_ref", reasoning_ref)),
                               ("reasoning", reasoning_ref), ("effort", effort_ref), ("cache", cache_ref),
                               ("cacheExample", cache_example), ("billingBasis", billing_ref), ("usage", usage_ref),
                               ("streaming", streaming_ref), ("toolSource", tools_source), ("tools", tools_ref),
                               ("lifecycle", lifecycle_ref))
            if ref is not None
        }
        metadata_evidence[deployment].update({
            "feature." + field: ref for field, ref in row["capabilities"].get("feature_sources", {}).items()
        })
        for field, guidance in row.get("request_guidance", {}).items():
            ref = guidance["evidence_ref"]
            record_evidence(ref, deployment)
            metadata_evidence[deployment]["guidance." + field] = ref
        if not {"context_tokens", "max_output_tokens"} <= wire_model.get("limits", {}).keys():
            missing_limits.append(deployment)
        route_record = (definitions[provider] if route == "default" else
                        next(item for item in definitions[provider]["routes"] if item["id"] == route))
        inventory_row = {
            "provider": provider, "route": route, "model": model,
            "sourceFile": str(path), "protocol": route_record["protocol"],
            "baseUrl": route_record["base_url"], "auth": route_record["auth"]["mode"],
            "discovery": route_record.get("discovery", {}),
            "limits": row.get("limits", {}),
            **({"routing": row["routing"]} if "routing" in row else {}),
            **({"billingBasis": row["billing_basis"]} if "billing_basis" in row else {}),
            **({"requestGuidance": row["request_guidance"]} if "request_guidance" in row else {}),
            "lifecycle": {key: row[key] for key in ("status", "retires_at", "retirement_date", "replacement") if key in row},
            "lifecycleEvidenceRef": lifecycle_ref,
            "capabilities": row["capabilities"], "reasoning": row["reasoning"], "cache": row["cache"],
            "toolCallingStatus": tool_calling_status(row["capabilities"]),
            "textStreamQualification": ("conformance_recorded" if streaming_qualified(row, editorial_evidence)
                                        else "historical_incomplete_visible_text" if streaming_ref is not None else "missing"),
            "priceEvidenceRefs": sorted({observation["evidence_ref"]
                                        for observation in row.get("price_observations", [])}),
            "priceUnits": sorted({observation["unit"] for observation in row.get("price_observations", [])}),
        }
        deployment_inventory.append(inventory_row)
        if identity not in model_groups:
            held.append({"deployment": deployment, "reason": "no_price_observation"})
            inventory_row["priceCandidate"] = "no_price_observation"
            continue
        series, reason = normalize_prices(*identity, model_groups[identity], editorial_evidence)
        if reason:
            held.append({"deployment": deployment, "reason": reason})
            inventory_row["priceCandidate"] = reason
            continue
        inventory_row["priceCandidate"] = "normalized_candidate_only"
        for price in series:
            evidence_id = record_evidence(price["evidenceRef"], deployment)
            prices.append({**price, "evidenceRef": evidence_id})
    require(all(record["models"] for record in providers.values()), "providers", "Each provider needs a model")
    bundle = {
        "schemaVersion": 1, "channel": channel, "epoch": epoch, "sequence": sequence,
        "providers": list(providers.values()), "prices": prices, "evidence": list(signed_evidence.values()),
        "changes": [],
    }
    report = {
        "providerCount": len(providers), "deploymentCount": len(models), "ratePeriods": len(prices),
        "priceHeld": held, "incompleteModelLimits": missing_limits,
        "reasoningEvidenceRefs": reasoning_evidence, "sourceEvidenceRefs": evidence_aliases,
        "metadataCoverage": metadata_coverage, "metadataEvidenceRefs": metadata_evidence,
        "deploymentInventory": deployment_inventory,
    }
    tool_coverage = defaultdict(Counter)
    for row in deployment_inventory:
        tool_coverage[row["provider"]][row["toolCallingStatus"]] += 1
    report["toolCallingCoverage"] = tool_coverage
    return bundle, report


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("channel", choices=["stable", "staging"])
    cli.add_argument("epoch", type=int)
    cli.add_argument("sequence", type=int)
    cli.add_argument("--report", action="store_true", help="emit the review report instead of bundle JSON")
    args = cli.parse_args()
    try:
        bundle, report = normalize(args.source, args.channel, args.epoch, args.sequence)
    except CatalogError as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(report if args.report else bundle, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
