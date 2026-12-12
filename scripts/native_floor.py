"""Compare normalized deployment facts with the pinned native client snapshot.

Only the exact default route can replace an existing native route. Keep
the arithmetic here descriptive. The client owns time, usage and admission.
"""

from collections import Counter, defaultdict
from fractions import Fraction

from catalog_prices import require


def flat_rates(prices):
    """A single open-ended flat USD schedule, in integer microcents per million tokens."""
    if not prices:
        return None, "missing_rates"
    price = prices[0]
    if (len(prices) != 1 or price.get("effectiveUntil") is not None
            or price.get("contextTiers") or price.get("timeRules")):
        return None, "schedule_review"
    if price["unit"] != "USD" or price["scale"] != 8:
        return None, "unit_review"
    amounts = {}
    for rate in price["rates"]:
        meter = rate["meter"]
        if rate["quantityUnit"] != "tokens" or rate["per"] != 1_000_000 or meter in amounts:
            return None, "meter_review"
        scaled = Fraction(rate["amount"]) * 100_000_000
        if scaled.denominator != 1:
            return None, "precision_review"
        amounts[meter] = scaled.numerator
    return amounts, None


def control_changes(snapshot, model):
    """Only native request parameters default to accepted. Other missing facts stay unknown."""
    restrictions = snapshot.get("requestCapabilities", {})
    native = {"tools": restrictions.get("toolCall", True),
              "structured_output": restrictions.get("structuredOutput", True),
              "vision": restrictions.get("attachment", True)}
    # An empty descriptor means reasoning with no adjustable control.
    native["reasoning"] = snapshot.get("reasoning") is not None
    return [{"field": "capabilities." + field, "before": native.get(field), "after": value}
            for field, value in sorted(model.get("capabilities", {}).items())
            if (value is False and native.get(field) is not False)
            or (value is True and native.get(field) is False)]


def compare_default(provider, snapshot, row, field_changes):
    route, model = row["route"], row["model"]
    expected = {"recipient": {"protocol": provider["protocol"], "auth": {"mode": provider["auth"]},
                              "base_url": provider["baseUrl"]},
                "limits": snapshot["limits"], "reasoning": snapshot.get("reasoning")}
    observed = {"recipient": {"protocol": row["profile"]["protocol"], "auth": route["auth"],
                              "base_url": route["base_url"]},
                "limits": model.get("limits"), "reasoning": model.get("reasoning")}
    changes = field_changes(expected, observed)
    holds = [field for field in expected if expected[field] != observed[field]]
    if model.get("kind") != "chat" or model.get("status", "active") != "active" or model.get("retires_at"):
        holds.append("lifecycle_review")
    effective = {key: row["profile"][key] for key in ("preset", "compat")}
    profile_changes = field_changes(provider["profile"], effective, "profile")
    if profile_changes or route.get("limits"):
        holds.append("profile_review")
        changes.extend(profile_changes)
    controls = control_changes(snapshot, model)
    if controls or snapshot.get("requestCapabilities"):
        holds.append("request_controls_review")
        changes.extend(controls)
    if row["billing"]:
        holds.append("billing_review")
    if snapshot["contextTiers"]:
        holds.append("native_tier_review")
    amounts, reason = flat_rates(row["tariff"])
    if reason:
        holds.append(reason)
    elif amounts != snapshot["microcentsPerMillionTokens"]:
        holds.append("rate_difference")
    return {"holds": holds, "changes": changes, "candidateRates": amounts,
            "effectiveFrom": row["tariff"][0]["effectiveFrom"] if amounts is not None else None,
            "priceEvidence": row["evidence"]["priceCandidate"]}


def compare_native(providers, models, selected, field_changes):
    """Account for each shipped model, including IDs entirely outside curation."""
    by_pair = defaultdict(list)
    for (provider, route, model), candidate in sorted(selected.items()):
        if route != "default":
            by_pair[provider, model].append({"route": route, "protocol": candidate["profile"]["protocol"]})
    result = []
    for key, snapshot in sorted(models.items()):
        provider, route, model = key
        require(route == "default" and provider in providers, key, "Check the native review export")
        owner = providers[provider]
        rates = snapshot["microcentsPerMillionTokens"]
        require({"input_tokens", "output_tokens"} <= rates.keys()
                and all(type(rate) is int and rate >= 0 for rate in rates.values()),
                key, "Expected exact nonnegative native token rates")
        alternatives = by_pair[provider, model]
        scope = "default" if key in selected else "named_only" if alternatives else "absent"
        item = {"deployment": list(key), "protocol": owner["protocol"], "coverage": scope,
                "starter": model == owner["starterModel"], "alternatives": alternatives,
                "snapshotPreset": owner["profile"]["preset"],
                "snapshotControls": snapshot.get("requestCapabilities", {}),
                "snapshotTiers": snapshot["contextTiers"],
                "snapshotRates": rates, "holds": [scope]}
        if key in selected:
            item.update(compare_default(owner, snapshot, selected[key], field_changes))
        result.append(item)
    require({item["deployment"][0] for item in result if item["starter"]} == set(providers),
            "native", "Every starter must be a shipped model of its own provider")
    return {"rows": result, "coverage": Counter(row["coverage"] for row in result),
            "holds": Counter(reason for row in result for reason in row["holds"])}
