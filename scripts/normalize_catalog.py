"""Compile audited editorial files to a candidate for the pinned runtime validator."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

from catalog_prices import CatalogError, audit_source, require, utc


WIRE_METERS = {
    "input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens",
    "reasoning_tokens", "output_images", "output_audio_seconds", "output_video_seconds", "requests",
}
EDITORIAL_LIMITS = {"context_label", "context_evidence_ref", "output_evidence_ref"}


def streaming_qualified(raw, evidence):
    ref = raw["capabilities"].get("streaming_evidence_ref")
    return ref is not None and evidence[ref]["streamingConformance"]["visibleTextEvidence"] == "observed"


def model_for_wire(raw, evidence):
    editorial = {"price_observations", "limits", "capabilities", "reasoning", "cache", "reasoning_evidence_ref", "lifecycle_evidence_ref"}
    model = {key: value for key, value in raw.items() if key not in editorial}
    limits = {key: value for key, value in raw.get("limits", {}).items() if key not in EDITORIAL_LIMITS}
    if limits:
        model["limits"] = limits
    capabilities = raw["capabilities"]
    flags = {}
    if capabilities["status"] == "documented":
        flags = {key: value for key, value in capabilities.items()
                 if key not in {"status", "evidence_ref", "streaming_evidence_ref", "streaming", "tools_evidence_ref"}}
        if capabilities.get("streaming") is False:
            flags["streaming"] = False
    # A documented streaming API is a metadata fact. Relavium interprets a
    # positive streaming flag as runtime eligibility, which requires distinct
    # conformance evidence for the exact deployment.
    if streaming_qualified(raw, evidence):
        flags["streaming"] = True
    if "tools_evidence_ref" in capabilities:
        flags["tools"] = True
    if flags:
        model["capabilities"] = flags
    if raw["reasoning"]["status"] == "documented":
        model["reasoning"] = {key: value for key, value in raw["reasoning"].items() if key not in {"status", "effortAliases"}}
    return model


def period_rows(rows, evidence):
    periods = defaultdict(list)
    for row in rows:
        evidence_ref = row["evidence_ref"]
        candidate_from = row.get("effective_from") or evidence[evidence_ref]["effectiveFrom"]
        candidate_until = row.get("effective_until")
        # Catalog wire timestamps are exact at millisecond precision. An unsupported
        # source timestamp is held instead of changing when its price takes effect.
        for value in (candidate_from, candidate_until):
            if value and utc(value).microsecond % 1000:
                return {}, "timestamp_precision"
        periods[(candidate_from, candidate_until)].append(row)
    return periods, None


def wire_rates(tier):
    return [
        {"meter": rate["meter"], "amount": rate["amount"],
         "per": rate["per"], "quantityUnit": rate["quantity_unit"]}
        for rate in sorted(tier["rates"], key=lambda rate: rate["meter"])
    ]


def rate_series(rows):
    sorted_rows = sorted(rows, key=lambda row: row.get("min_input_tokens", 0))
    tiers = []
    next_boundary = 0
    meters = None
    for row in sorted_rows:
        beginning = row.get("min_input_tokens", 0)
        end = row.get("max_input_tokens")
        if beginning != next_boundary:
            return [], "incomplete_context_tiers"
        rates = wire_rates(row)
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
    if any("condition" in rate or rate["meter"] not in WIRE_METERS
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


def normalize(root, channel, epoch, sequence):
    require(channel in {"stable", "staging"}, "generation", "Use a supported channel")
    require(all(type(value) is int and 0 < value <= 2**53 - 1 for value in (epoch, sequence)),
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
        evidence_id = ("tool-round-trip-" + sha256(deployment.encode()).hexdigest()
                       if tool_round_trip else
                       "deployment-" + sha256((ref + "\0" + deployment).encode()).hexdigest())
        source = {key: value for key, value in editorial_evidence[ref].items()
                  if key not in {"reviewUrl", "metadataRoutes", "streamingConformance", "toolRoundTrip"}}
        signed_evidence[evidence_id] = {**source, "id": evidence_id, "appliesTo": deployment}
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
        if row["capabilities"]["status"] == "documented":
            record_evidence(row["capabilities"].get("evidence_ref", reasoning_ref), deployment)
        streaming_ref = row["capabilities"].get("streaming_evidence_ref")
        if streaming_ref is not None:
            record_evidence(streaming_ref, deployment)
        tools_ref = row["capabilities"].get("tools_evidence_ref")
        if tools_ref is not None:
            record_evidence(tools_ref, deployment, tool_round_trip=True)
        cache_ref = row["cache"].get("evidence_ref")
        if cache_ref is not None:
            record_evidence(cache_ref, deployment)
        lifecycle_ref = row.get("lifecycle_evidence_ref")
        if lifecycle_ref is not None:
            record_evidence(lifecycle_ref, deployment)
        for table, field in (("capabilities", "status"), ("reasoning", "status"), ("cache", "mode")):
            metadata_coverage[table][row[table][field]] += 1
        metadata_evidence[deployment] = {
            table: ref
            for table, ref in (("capabilities", row["capabilities"].get("evidence_ref", reasoning_ref)),
                               ("reasoning", reasoning_ref), ("cache", cache_ref),
                               ("streaming", streaming_ref), ("tools", tools_ref), ("lifecycle", lifecycle_ref))
            if ref is not None
        }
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
            "lifecycle": {key: row[key] for key in ("status", "retires_at", "replacement") if key in row},
            "lifecycleEvidenceRef": lifecycle_ref,
            "capabilities": row["capabilities"], "reasoning": row["reasoning"], "cache": row["cache"],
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
