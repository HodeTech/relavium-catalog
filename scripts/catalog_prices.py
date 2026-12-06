"""Validate draft catalog prices and report source changes before publication."""

import argparse
from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import re
import sys
import tomllib
from urllib.parse import urlsplit


DECIMAL = re.compile(r"[0-9]+(?:\.[0-9]+)?")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z")
METHODS = {"provider_api", "published_documentation", "contract", "approved_manual"}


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


def read_evidence(root, known_models):
    evidence = {}
    for path in sorted(directories(root, "evidence").glob("*.json")):
        where = path.relative_to(root)
        row = read_record(root, path, lambda raw: json.loads(raw, object_pairs_hook=unique_object))
        provider, target = row.get("provider"), row.get("appliesTo")
        require(row.get("id") == path.stem, where, "Evidence ID must match its filename")
        require(text(provider) and text(target) and provider in known_models and
                (target == provider or target in known_models[provider]), where,
                "Evidence must identify an existing provider or its exact model")
        require(text(row.get("method")) and row["method"] in METHODS, where, "Invalid evidence method")
        try:
            address = urlsplit(row["sourceUrl"]) if text(row.get("sourceUrl")) else None
        except ValueError as error:
            raise CatalogError(f"{where}: Invalid source URL") from error
        require(address and address.scheme == "https" and address.hostname and
                address.username is None and address.password is None and
                not any(ch.isspace() for ch in row["sourceUrl"]), where, "Expected a public HTTPS source URL")
        for field in ("retrievedAt", "effectiveFrom"):
            parse_date(row.get(field), where, field, UTC, utc)
        if "sourceSha256" in row:
            require(isinstance(row["sourceSha256"], str) and
                    re.fullmatch(r"[a-f0-9]{64}", row["sourceSha256"]), where, "Invalid source SHA-256")
        evidence[path.stem] = row
    return evidence


def inspect_observation(row, evidence, provider, model, route, where):
    require(isinstance(row, dict), where, "Expected a price observation table")
    ref = row.get("evidence_ref")
    require(text(ref) and ref in evidence, where, "Missing referenced price evidence")
    source = evidence[ref]
    require(source["provider"] == provider and source["appliesTo"] in (provider, model), where,
            "Price evidence must match the provider and model")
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
        # A calendar date without a timezone cannot order an exact UTC instant.
        if (any(a_days) or any(b_days)) and (any(a_instants) or any(b_instants)):
            continue
        if overlaps(a_context, b_context, True) and overlaps(a_days, b_days, True) and overlaps(a_instants, b_instants, False):
            a_rates, b_rates = effective_rates(a), effective_rates(b)
            require(all(a_rates[meter] == b_rates[meter] for meter in a_rates.keys() & b_rates.keys()),
                    where, "Conflicting price intervals for the same meter and condition")


def audit(root):
    providers = {}
    for path in sorted(directories(root, "providers").glob("*.toml")):
        source = read_record(root, path, tomllib.loads)
        routes = source.get("routes", [])
        require(source.get("id") == path.stem and isinstance(routes, list) and
                all(isinstance(route, dict) and text(route.get("id")) for route in routes),
                path.relative_to(root), "Invalid provider ID or routes")
        providers[path.stem] = {"default", *(route["id"] for route in routes)}
    known_models = {provider: set() for provider in providers}
    files = []
    for directory in sorted(directories(root, "models").iterdir()):
        provider = directory.name
        require(directory.is_dir() and not directory.is_symlink() and provider in providers,
                directory.relative_to(root), "Expected a model directory for an existing provider")
        for path in sorted(directory.glob("*.toml")):
            source = read_record(root, path, tomllib.loads)
            model, route = source.get("id"), source.get("route", "default")
            where = path.relative_to(root)
            require(text(model) and model not in known_models[provider], where, "Missing or duplicate model ID")
            require(text(route) and route in providers[provider], where, "Unknown model route")
            known_models[provider].add(model)
            files.append((where, provider, model, route, source))
    evidence = read_evidence(root, known_models)
    groups = defaultdict(list)
    for path, provider, model, route, source in files:
        observations = source.get("price_observations", [])
        require(isinstance(observations, list), path, "Expected an array of price observations")
        scopes = defaultdict(list)
        for index, row in enumerate(observations, start=1):
            observation = inspect_observation(row, evidence, provider, model, route, f"{path} observation {index}")
            clean = observation[0]
            key = (provider, model, route, clean["scope"], clean["unit"])
            scopes[key].append(observation)
        for key, rows in scopes.items():
            check_scope(rows, path)
            groups[key] = sorted((row[0] for row in rows), key=lambda row: json.dumps(row, sort_keys=True))

    summary = {
        "providers": len(providers), "models": len(files), "evidence": len(evidence),
        "pricedModels": len({key[:2] for key in groups}),
        "observations": sum(len(rows) for rows in groups.values()),
        "observationOnly": sum(row.get("observation_only", False) for rows in groups.values() for row in rows),
    }
    return summary, groups


def compare(before, after):
    changes = []
    for key in sorted(before.keys() | after.keys()):
        previous, current = before.get(key, []), after.get(key, [])
        if previous == current:
            continue
        identity = dict(zip(("provider", "model", "route", "scope", "unit"), key))
        changes.append({**identity, "before": previous, "after": current})
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--against", type=Path, help="Compare with a previous source tree")
    args = parser.parse_args()
    try:
        summary, current = audit(args.source)
        result = {"summary": summary}
        if args.against:
            _, before = audit(args.against)
            result["changes"] = compare(before, current)
        print(json.dumps(result, indent=2))
    except CatalogError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
