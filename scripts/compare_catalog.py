"""Compare a draft against the pinned source, Pages selection and Relavium reader."""

import argparse
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib

from build_catalog_site import ROOT, json_bytes, project_source
from catalog_prices import (FEATURE_SOURCE_FIELDS, ROUTING_FIELDS, CatalogError, audit_source,
                            missing_controls, read_record, require, unique_object, utc)
from normalize_catalog import normalize, wire_evidence
from native_floor import compare_native

FIXTURES = ROOT / "test/fixtures"
REVIEW = FIXTURES / "catalog-comparison-v1"
CONTRACT = FIXTURES / "runtime-contract-v1"
MAX_BYTES = 24 * 1024 * 1024
# The pinned client's native protocols resolve on default even for named listings.
NATIVE_PROVIDERS = frozenset({"anthropic", "deepseek", "gemini", "openai"})


def digest(value):
    return sha256(json_bytes(value)).hexdigest()


def checked_fixture(name, expected):
    path = REVIEW / name
    with (gzip.open(path) if path.suffix == ".gz" else path.open("rb")) as stream:
        data = stream.read(MAX_BYTES + 1)
    require(len(data) <= MAX_BYTES and sha256(data).hexdigest() == expected, name, "Check the reviewed fixture digest")
    return json.loads(data, object_pairs_hook=unique_object)


def deployment(row):
    return (row["provider"], row.get("route", "default"), row["model"] if "model" in row else row["id"])


def index(rows, key=deployment):
    result = {}
    for row in rows:
        identity = key(row)
        require(identity not in result, identity, "Duplicate review identity")
        result[identity] = row
    return result


def add_limit_evidence(selected, browser, evidence, policy):
    # Include approved numeric limit sources. Editorial labels and
    # prices are outside this exchange, including their evidence.
    for model in browser["models"]:
        scope = "/".join(deployment(model))
        output = ("setup_output", "setup_max_output_tokens") if "setup_max_output_tokens" in model.get("limits", {}) else (
            "output", "max_output_tokens")
        for kind, field in (("context", "context_tokens"), output):
            ref = model.get("limitSources", {}).get(kind)
            if ref and field in model.get("limits", {}):
                entry = wire_evidence(evidence, ref, scope)
                selected[entry["id"]] = entry
        inventory = policy["providers"][model["provider"]].get("inventory")
        if inventory and inventory in model.get("modelSources", []) and any(
            field in model.get("limits", {}) for field in ("context_tokens", "max_output_tokens")
        ):
            entry = wire_evidence(evidence, inventory, scope)
            selected[entry["id"]] = entry


def snapshot(root, *, metadata_evidence=None):
    bundle, report = normalize(root, "staging", 1, 1)
    policy = read_record(root, root / "browser-publication.toml", tomllib.loads)
    browser = project_source(root, policy)
    # Retain digests for held observations and conformance details absent from the wire.
    # Private source notes and URLs with review-only parameters stay in curation.
    _, _, evidence, _, models = audit_source(root, include_all_evidence=True)
    if metadata_evidence is not None:
        selected = {}
        for row in bundle["evidence"]:
            refs = report["metadataEvidenceRefs"][row["appliesTo"]].values()
            if report["sourceEvidenceRefs"][row["id"]] in refs:
                selected[row["id"]] = row
        add_limit_evidence(selected, browser, evidence, policy)
        metadata_evidence.extend(selected.values())
    rows = index(report["deploymentInventory"])
    for path, provider, model, route, raw in models:
        item = rows[provider, route, model]
        references = set(report["metadataEvidenceRefs"]["/".join((provider, route, model))].values())
        references.update(item["priceEvidenceRefs"])
        if "routing" in item:
            references.add(item["routing"]["evidence_ref"])
        references.update(value for field, value in item["limits"].items() if field.endswith("_evidence_ref"))
        item["evidence"] = {ref: digest(evidence[ref]) for ref in references}
        item["observations"] = digest(raw.get("price_observations", []))
        item["sourceFile"] = path.as_posix()
    selection = [{"provider": row["provider"], "route": row["route"], "model": row["id"]}
                 for row in browser["models"]]
    return {"bundle": bundle, "inventory": list(rows.values()), "selection": selection,
            "projection": digest(browser), "approvedProjection": policy["projection_sha256"],
            "policy": digest(policy), "evidence": {key: digest(row) for key, row in evidence.items()}}


def prepare_contract(directory, expected):
    for name in ("contract.json", "catalog-bundle-v1.schema.json", "catalog-bundle-v1.cases.json"):
        (directory / name).write_bytes((CONTRACT / name).read_bytes())
    with gzip.open(CONTRACT / "catalog-contract-v1.mjs.gz") as compressed:
        (directory / "catalog-contract-v1.mjs").write_bytes(compressed.read(1024 * 1024 + 1))
    command = ["node", "--experimental-strip-types", str(ROOT / "scripts/review-bundle.ts"), str(directory), expected]
    # Verify hashes, schema and every positive and negative case before normalization.
    subprocess.run(command, check=True)
    return command


def review_bundles(directory, command, bundles):
    files = []
    for number, bundle in enumerate(bundles):
        path = directory / f"candidate-{number}.json"
        path.write_bytes(json_bytes(bundle))
        files.append(path)
    reviewed = subprocess.run([*command, *files], check=True, stdout=subprocess.PIPE)
    return [json.loads(line) for line in reviewed.stdout.splitlines()]


def billing(provider):
    # Price eligibility applies across every route, including a route with no model yet.
    return {k: v for k, v in provider.get("billing", {}).items() if k != "description"}


def connections(bundle, providers=None):
    # Project every approved destination independently from the model list.
    result = {}
    for provider_id, row in index(bundle["providers"], lambda p: p["id"]).items():
        if providers is not None and provider_id not in providers:
            continue
        routes = index(row.get("routes", []), lambda route: route["id"])
        default = {field: row[field] for field in ("protocol", "auth", "base_url", "limits",
                   "discovery", "compat", "preset") if field in row}
        result[provider_id] = {"billing": billing(row), "routes": {"default": default, **routes},
                               "overrides": index(row.get("model_overrides", []), lambda model: model["model"])}
    return result


def deployments(bundle, profiles):
    resolved = index(profiles)
    result = {}
    for provider in bundle["providers"]:
        routes = {"default": provider, **index(provider.get("routes", []), lambda row: row["id"])}
        patches = index(provider.get("model_overrides", []), lambda row: row["model"])
        for model in provider.get("models", []):
            route = model.get("route", "default")
            key = (provider["id"], route, model["id"])
            require(key not in result, key, "Duplicate deployment")
            target = routes[route]
            result[key] = {
                "profile": dict(resolved[key]),
                "billing": billing(provider),
                "route": {field: target.get(field) for field in
                          ("protocol", "auth", "base_url", "limits", "discovery", "compat", "preset")},
                "override": patches.get(model["id"]),
                "model": {k: v for k, v in model.items() if k not in ("name", "route")},
                "display": {"name": model.get("name"), "provider": provider["name"],
                            "billing": provider.get("billing", {}).get("description"),
                            **{k: provider.get(k) for k in ("description", "operator", "links")}},
            }
    require(result.keys() == resolved.keys(), "profiles", "Expected a profile for every exact deployment")
    return result


def field_changes(before, after, path=""):
    if before is None and isinstance(after, dict) and after:
        before = {}
    if after is None and isinstance(before, dict) and before:
        after = {}
    if isinstance(before, dict) and isinstance(after, dict):
        return [item for key in sorted(before.keys() | after.keys())
                for item in field_changes(before.get(key), after.get(key), f"{path}.{key}" if path else key)]
    if before == after:
        return []
    return [{"field": path, "before": before, "after": after}]


def affected(before, after):
    changes = []
    for key in sorted(before.keys() | after.keys()):
        old, new = before.get(key), after.get(key)
        if old is None or new is None:
            diff = [{"field": "deployment", "before": old is not None, "after": new is not None}]
        else:
            diff = field_changes(old, new)
        if diff:
            display_only = all(item["field"].startswith("display.") for item in diff)
            changes.append({"deployment": list(key), "changes": diff,
                            "dependentProofs": [] if display_only else sorted({ref for row in (old, new) if row is not None
                                                       for ref in [row.get("profile", {}).get("toolProof"),
                                                                   row.get("evidence", {}).get("capabilities", {}).get("streaming_evidence_ref")]
                                                       if ref}),
                            "kind": "display" if display_only else "runtime"})
    return changes


def draft_view(data, review):
    rows = deployments(data["bundle"], review["profiles"])
    inventory = index(data["inventory"])
    selection = index(data["selection"])
    require(rows.keys() == inventory.keys() and selection.keys() <= rows.keys(),
            "selection", "Inventory and public selection must resolve to existing deployments")
    prices = defaultdict(list)
    for price in data["bundle"]["prices"]:
        prices[deployment(price)].append(price)
    for key, row in rows.items():
        row.update(selected=key in selection, evidence=inventory[key], tariff=prices[key])
    return rows


def directory(providers, selected, *, published_only=False):
    counts = Counter(key[0] for key in selected)
    return {item["id"]: {"id": item["id"], "name": item["name"],
                          "modelCount": counts[item["id"]] if published_only else len(item["models"]),
                          "publishedModels": counts[item["id"]]}
            for item in providers if not published_only or counts[item["id"]]}


def native_inventory(pins):
    native = checked_fixture("native-review-v1.json.gz", pins["nativeSha256"])
    providers = index(native["providers"], lambda p: p["id"])
    require(native["version"] == 1 and providers.keys() == NATIVE_PROVIDERS, "native",
            "Check the native providers against the withdrawal policy")
    return providers, index(native["models"])


def packaged_features(row):
    """Project only fields in the CLI feature schema.

    For example, parallelTools is a browser claim. The complete publication
    digest covers it, and an extra CLI field fails the exact feature comparison.
    """
    result = {name: row[name] for name in ("provider", "route", "id")}
    result["prices"] = row["prices"]
    if "pricingIncomplete" in row:
        result["pricingIncomplete"] = row["pricingIncomplete"]
    if "context_label" in row["limits"]:
        result["contextLabel"] = row["limits"]["context_label"]
    # Public rows can omit an unreported claim. Keep that absence when
    # comparing the client, including for a model that has no effort knob.
    for target, section, field in (("tools", "toolCalling", "status"), ("reasoning", "reasoning", "status"),
                                   ("cache", "cache", "mode")):
        if section in row:
            result[target] = row[section][field]
    for section, keys in (("capabilities", ("streaming", "vision", "videoInput", "audioInput", "structuredOutput")),
                          ("reasoning", ("effortValues", "effortForwarded", "effortAliases", "toggle"))):
        result.update({key: row[section][key] for key in keys if key in row.get(section, {})})
    if row.get("reasoning", {}).get("toggleEffortValues"):
        # The CLI can only represent an unconditional switch.
        result.pop("toggle", None)
    return result


def selected_connections(bundle, selected):
    result = connections(bundle, {key[0] for key in selected})
    for provider, value in result.items():
        routes = {key[1] for key in selected if key[0] == provider}
        models = {key[2] for key in selected if key[0] == provider}
        value["routes"] = {k: v for k, v in value["routes"].items() if k == "default" or k in routes}
        value["overrides"] = {k: v for k, v in value["overrides"].items() if k in models}
    return result


def is_metadata_addition(change):
    field = change["field"]
    if field == "evidence.cache.mode":
        return change["before"] == "unverified" and change["after"] in {
            "automatic", "automatic_and_explicit", "endpoint_dependent", "prefix_matching"}
    if field == "evidence.reasoning.status":
        return (change["before"] in {"unverified", "advertised"}
                and change["after"] in {"advertised", "documented", "no_effort_control", "no_reasoning_parameter"})
    if field == "evidence.cache.evidence_ref" and change["before"] is not None:
        if change["after"] == "amazon-bedrock-openai-caching-2026-12-18":
            return change["before"].startswith(("amazon-bedrock-us.openai.gpt-", "amazon-bedrock-us-openai-gpt-",
                                                "amazon-bedrock-global-openai-gpt-"))
        return (change["before"] == "openrouter-openai-gpt-6.3-astra-model-2026-12-12"
                and change["after"] == "openrouter-prompt-caching-2026-12-18")
    if field == "evidence.limits.context_label":
        return (change["before"], change["after"]) in (("1M", None), (None, "131K"))
    if field == "evidence.limits.context_evidence_ref":
        if change["before"] is None:
            return isinstance(change["after"], str) and change["after"].startswith((
                "minimax-", "openrouter-", "fireworks-ai-gpt-oss-120b-features-"))
        return (isinstance(change["before"], str) and change["before"].startswith("anthropic-limits-")
                and isinstance(change["after"], str) and change["after"].startswith("anthropic-claude-"))
    if field.startswith("evidence.evidence.anthropic-limits-"):
        # The old shorthand is superseded. Its hashed evidence stays in the archive.
        return change["after"] is None
    if change["before"] is not None or change["after"] is None:
        return False
    if field.startswith(("evidence.evidence.", "evidence.reasoning.effortAliases.")):
        return True
    if field.startswith("evidence.capabilities.feature_sources."):
        return field.removeprefix("evidence.capabilities.feature_sources.") in FEATURE_SOURCE_FIELDS
    if field.startswith("evidence.requestGuidance."):
        parts = field.split(".")
        return (len(parts) == 4 and parts[2] in {
                    "toolCalling", "cacheMode", "reasoningControls", "availability", "access", "outputBudget",
                    "structuredOutput"}
                and parts[3] in {"note", "evidence_ref"})
    if field.startswith("evidence.routing."):
        return field.removeprefix("evidence.routing.") in ROUTING_FIELDS
    if field == "evidence.limits.output_bound":
        return change["after"] == "remaining_context"
    if field == "evidence.limits.default_visible_output_tokens":
        return change["after"] == 128000
    if field == "evidence.cache.implicit_example_ref":
        return change["after"] == "xiaomi-mimo-v2.6-pro-cache-example-2026-12-20"
    if field in {"evidence.reasoning.effortBudgetExclusive", "evidence.capabilities.streaming"}:
        return change["after"] is True
    if field in {
        "evidence.limits.output_by_thinking.enabled", "evidence.limits.output_by_thinking.disabled",
        "evidence.reasoning.effortForwarded", "evidence.reasoning.defaultEffort", "evidence.reasoning.effort_evidence_ref",
        "evidence.reasoning.defaultEnabled", "evidence.reasoning.mandatory",
        "evidence.reasoning.supportsTokenBudget", "evidence.reasoning.persistent",
        "evidence.reasoning.defaultBudgetTokens", "evidence.reasoning.budgetTokens.min",
        "evidence.reasoning.budgetTokens.max", "evidence.reasoning.effortRange.min",
        "evidence.reasoning.effortRange.max", "evidence.reasoning.toggleEffortValues",
        "evidence.cache.minPromptTokens", "evidence.cache.automaticRequiresOptIn", "evidence.cache.minExplicitTtlSeconds",
        "evidence.cache.implicitEndpoints", "evidence.cache.activeEndpoints",
        "evidence.cache.explicitTtlSeconds", "evidence.cache.defaultExplicitTtlSeconds",
    }:
        return True
    if field in {"evidence.limits.output_label", "evidence.cache.status", "evidence.cache.evidence_ref", "evidence.limits.output_evidence_ref"}:
        return True
    prefix, _, name = field.partition(".")
    return prefix in {"model", "evidence"} and name in {
        "capabilities.prompt_cache", "capabilities.reasoning", "capabilities.structured_output",
        "capabilities.audio_input", "capabilities.parallel_tools",
        "capabilities.vision", "capabilities.video_input", "limits.max_output_tokens", "limits.context_tokens",
        "reasoning.effortValues", "reasoning.toggle",
    }


# These two list prices expired. Their replacements are inspection-only.
# Neither a new tariff nor a change to another candidate is part of this review.
WITHDRAWN_CANDIDATES = {
    ("deepinfra", "default", "deepseek-ai/DeepSeek-V4.1-Flash"),
    ("deepinfra", "default", "Qwen/Qwen3.8-27B"),
}


def reviewed_prices(previous, current, update):
    withdrawn = update.get("withdrawnPriceCandidates", [])
    if not withdrawn:
        return previous == current
    if withdrawn != [list(key) for key in sorted(WITHDRAWN_CANDIDATES)]:
        return False
    if not WITHDRAWN_CANDIDATES <= set(map(tuple, update["quoteUpdates"])):
        return False
    retained = [price for price in previous if deployment(price) not in WITHDRAWN_CANDIDATES]
    return (WITHDRAWN_CANDIDATES <= {deployment(price) for price in previous}
            and retained == current)


def reviewed_existing_rows(before, rows, update):
    """Reject any existing-row changes outside the pinned reviews."""
    removed = set(map(tuple, update.get("removals", [])))
    quotes = set(map(tuple, update.get("quoteUpdates", [])))
    claims = set(map(tuple, update.get("draftClaims", [])))
    updates = set(map(tuple, update.get("metadataUpdates", [])))
    notes = set(map(tuple, update.get("priceNoteUpdates", [])))
    withdrawn = set(map(tuple, update.get("withdrawnPriceCandidates", [])))
    if not withdrawn <= WITHDRAWN_CANDIDATES & quotes & updates:
        return False
    if not notes <= updates or notes & quotes:
        return False
    if not (removed | quotes | claims | updates) <= before.keys() or not before.keys() <= rows.keys():
        return False
    if updates and digest(affected({k: before[k] for k in updates}, {k: rows[k] for k in updates})) != update.get("metadataDeltaSha256"):
        return False
    for key, old in before.items():
        expected = {**old, "selected": False} if key in removed else old
        prior, latest = old["evidence"], rows[key]["evidence"]
        metadata = dict(prior)
        added = set()
        if key in quotes:
            if key in withdrawn:
                if (not old["tariff"] or prior["priceCandidate"] != "normalized_candidate_only"
                        or latest["priceCandidate"] != "observation_only"):
                    return False
                expected = {**expected, "tariff": []}
                metadata["priceCandidate"] = "observation_only"
            elif key in {("deepinfra", "default", "moonshotai/Kimi-K3.1-Pro"),
                         ("fireworks-ai", "default", "accounts/fireworks/models/kimi-k3p1-pro")}:
                # Flex and Spot observations leave the entire prior tariff pinned.
                if key not in updates or rows[key]["tariff"] != old["tariff"]:
                    return False
            elif prior["priceCandidate"] != "observation_only":
                return False
            if (latest["observations"] == prior["observations"]
                    or not set(prior["priceEvidenceRefs"]) < set(latest["priceEvidenceRefs"])):
                return False
            added.update(set(latest["priceEvidenceRefs"]) - set(prior["priceEvidenceRefs"]))
            metadata.update(observations=latest["observations"], priceEvidenceRefs=latest["priceEvidenceRefs"])
        if key in claims:
            # Only fill absent advertised flags on drafts outside both selections.
            caps, new = prior["capabilities"], latest["capabilities"]
            flags = new.keys() - caps.keys()
            if key in updates:
                flags.discard("prompt_cache")
                flags.discard("feature_sources")
                flags.difference_update(new.get("feature_sources", {}))
            if (old["selected"] or caps["status"] != "advertised" or not flags
                    or not flags <= {"parallel_tools", "video_input", "structured_output"}):
                return False
            metadata["capabilities"] = {**caps, **dict.fromkeys(flags, True), "evidence_ref": new["evidence_ref"]}
            added.add(new["evidence_ref"])
        metadata["evidence"] = {**prior["evidence"], **{ref: latest["evidence"][ref] for ref in added}}
        # For these drafts the original shared inventory covered both flags
        # and reasoning. The new exact model feed now backs reasoning, and the
        # reviewed inventory above backs flags. Keep the old file pinned globally.
        shared = "openrouter-model-inventory-capabilities"
        if (key in claims & updates and key[0] == "openrouter" and shared in metadata["evidence"]
                and shared not in latest["evidence"] and "mandatory" in latest["reasoning"]):
            exact = "openrouter-" + key[2].replace("/", "-") + "-settings-2026-12-18"
            if exact not in latest["evidence"]:
                return False
            del metadata["evidence"][shared]
        expected = {**expected, "evidence": metadata}
        if key in updates:
            # Pin every changed value above. Permit only new, separately
            # reviewed model facts and the scoped corrections below.
            delta = field_changes(expected, rows[key])
            if key[:2] == ("fireworks-ai", "default") and key[2] in {
                    "accounts/fireworks/models/deepseek-v4p1-flash", "accounts/fireworks/models/glm-5p3",
                    "accounts/fireworks/models/kimi-k3p1-pro", "accounts/fireworks/models/gpt-oss-120b"}:
                # Read the exact public model value, never expand the rounded label.
                prefix = "fireworks-ai-" + key[2].replace("/", "-")
                ref = prefix + "-portal-2026-12-25"
                if latest["limits"].get("context_evidence_ref") == ref:
                    small = key[2].endswith("/gpt-oss-120b")
                    if ref not in latest["evidence"] or latest["limits"].get("context_tokens") != (
                            131072 if small else 1048576):
                        return False
                    old_ref = prefix + "-model"
                    allowed = {"evidence.limits.context_evidence_ref": (None if small else old_ref, ref)}
                    if not small:
                        allowed["evidence.limits.context_label"] = ("1040K", None)
                        allowed["evidence.evidence." + old_ref] = (prior["evidence"].get(old_ref), None)
                    delta = [c for c in delta if allowed.get(c["field"]) != (c["before"], c["after"])]
            # These six listings describe how access is billed. They have no token tariff.
            if key[:2] in {("alibaba", "default"), ("nvidia", "default")} and "billingBasis" in latest:
                kind, ref = (("plan_credits", "alibaba-plan-credits-2026-12-20") if key[0] == "alibaba"
                             else ("developer_access", "nvidia-developer-access-2026-12-20"))
                allowed = {"evidence.billingBasis.kind": (None, kind),
                           "evidence.billingBasis.evidence_ref": (None, ref)}
                if key[0] == "alibaba":
                    usage = "alibaba-token-plan-usage-2026-12-21"
                    if usage not in latest["evidence"] or latest["billingBasis"].get("usage_evidence_ref") != usage:
                        return False
                    allowed["evidence.billingBasis.usage_evidence_ref"] = (None, usage)
                if key[0] == "alibaba" and key[2] in {"qwen3.8-max", "qwen3.8-flash"}:
                    # The model-specific plan window is editorial and pinned by metadataDeltaSha256.
                    ref = f"alibaba-{key[2]}-plan-credits-2026-12-21"
                    if ref not in latest["evidence"] or latest["billingBasis"].get("evidence_ref") != ref:
                        return False
                    allowed["evidence.billingBasis.evidence_ref"] = (None, ref)
                    allowed["evidence.billingBasis.note"] = (None, latest["billingBasis"].get("note"))
                delta = [c for c in delta if allowed.get(c["field"]) != (c["before"], c["after"])]
            if key[:2] == ("nvidia", "default") and key[2] in {
                    "nvidia/nemotron-3-ultra-550b-a55b", "nvidia/nemotron-3.5-lightning-30b-a3b"}:
                # Both hosted ChatRequest schemas reject extra fields and lack tools.
                ref = "nvidia-" + key[2].replace("/", "-") + "-request-2026-12-20"
                allowed = {"evidence.capabilities.tools_source_ref": (None, ref),
                           "evidence.capabilities.tools": (None, False), "model.capabilities.tools": (None, False),
                           "evidence.capabilities.tools_status": ("unverified", "unsupported"),
                           "evidence.toolCallingStatus": ("unverified", "unsupported")}
                if latest["capabilities"].get("tools_source_ref") == ref and ref in latest["evidence"]:
                    delta = [c for c in delta if allowed.get(c["field"]) != (c["before"], c["after"])]
            if key in {("amazon-bedrock", "default", "qwen.qwen3-coder-480b-a35b-v1:0"),
                       ("amazon-bedrock", "mantle-chat", "qwen.qwen3-coder-next")}:
                ref = "amazon-bedrock-" + key[2].replace(":", "-") + "-thinking-2026-12-20"
                if ref in latest["evidence"] and latest["capabilities"].get("reasoning") is False:
                    delta = [c for c in delta if c != {
                        "field": "evidence.reasoning.status", "before": "unverified", "after": "unsupported"}]
            if key in notes:
                # The note-only review pins the complete observation delta.
                # Price references and the independently checked tariff stay fixed.
                if prior["observations"] == latest["observations"]:
                    return False
                delta = [c for c in delta if c["field"] != "evidence.observations"]
                if not delta:
                    continue
            if key[0] == "gemini" and latest["cache"].get("minPromptTokens") == 4096:
                delta = [c for c in delta if c != {
                    "field": "evidence.cache.evidence_ref", "before": "gemini-cache-controls",
                    "after": "gemini-implicit-minimum-2026-12-18"}]
            if (key[:2] == ("gemini", "default")
                    and key[2] in {"gemini-4-carbon", "gemini-4-hydrogen", "gemini-4-neon"}):
                # The current model pages shorten the label but keep the original API ID.
                label = key[2].split("-")[-1].capitalize()
                ref = f"gemini-{key[2]}-limits-2026-12-20"
                if ref in latest["evidence"] and latest["limits"].get("context_evidence_ref") == ref:
                    allowed = {"display.name": (f"Gemini 4 {label}", f"Gemini {label}"),
                               "evidence.limits.context_evidence_ref": (None, ref)}
                    delta = [c for c in delta if allowed.get(c["field"]) != (c["before"], c["after"])]
            if key[0] == "minimax" and "minimax-messages-parameters-2026-12-18" in latest["evidence"]:
                # The Messages parameter table now covers these two controls.
                old_ref = "minimax-" + key[2].lower() + "-controls-2026-12-15"
                delta = [c for c in delta if not (c["field"] == "evidence.evidence." + old_ref
                                                   and c["after"] is None)]
            if key == ("openrouter", "default", "deepseek/deepseek-v4.1-flash-1214") and key in quotes:
                # The new offer again matches the signed limit. No setup override remains.
                ref = "openrouter-deepseek-deepseek-v4.1-flash-1214-offer-2026-12-29"
                if (ref not in added or latest["limits"] != {**prior["limits"], "output_evidence_ref": ref}
                        or latest["limits"]["max_output_tokens"] != 393216):
                    return False
                delta = [c for c in delta if c["field"] != "evidence.limits.output_evidence_ref"]
            if key[:2] == ("moonshotai", "default") and key[2] in {
                    "kimi-k3", "kimi-k3.1-pro", "kimi-k3.1-pro-highspeed"}:
                # K3 exposes a TTL selector for implicit writes and rejects explicit breakpoints.
                ref = f"moonshotai-{key[2]}-chat-2026-12-29"
                if (ref not in latest["evidence"] or latest["cache"] != {
                        "mode": "automatic", "evidence_ref": ref, "automaticTtlSeconds": [300, 3600],
                        "defaultAutomaticTtlSeconds": 300}):
                    return False
                delta = [c for c in delta if not c["field"].startswith("evidence.cache.")]
            if key == ("deepinfra", "default", "inclusionAI/Ling-3.2-flash"):
                sunset = "deepinfra-inclusionai-ling-3.2-flash-sunset-2026-12-29"
                card = "deepinfra-inclusionai-ling-3.2-flash-replacement-2026-12-29"
                if (key not in removed or rows[key]["selected"] or not {sunset, card} <= latest["evidence"].keys()
                        or latest.get("requestGuidance", {}).get("availability", {}).get("evidence_ref") != card):
                    return False
                replacement = {"provider": "deepinfra", "model": "inclusionAI/Ling-3.3-flash"}
                lifecycle = {"status": "deprecated", "retirement_date": "2027-01-04", "replacement": replacement}
                if latest.get("lifecycle") != lifecycle or latest.get("lifecycleEvidenceRef") != sunset:
                    return False
                allowed = {"evidence.lifecycle.retirement_date": "2027-01-04",
                           "evidence.lifecycleEvidenceRef": sunset}
                for prefix in ("evidence.lifecycle", "model"):
                    allowed[prefix + ".status"] = "deprecated"
                    allowed.update({prefix + ".replacement." + k: v for k, v in replacement.items()})
                delta = [c for c in delta if c["before"] is not None or c["field"] not in allowed
                         or c["after"] != allowed[c["field"]]]
            if key[0] == "anthropic" and prior.get("lifecycleEvidenceRef") == "anthropic-model-lifecycle-recheck-2026-12-07":
                # The active status stays fixed. Replace the provider-wide source with the exact ID.
                old_ref = prior["lifecycleEvidenceRef"]
                new_ref = f"anthropic-{key[2]}-lifecycle-2026-12-22"
                if (old_ref not in prior["evidence"] or latest.get("lifecycleEvidenceRef") != new_ref
                        or new_ref not in latest["evidence"]
                        or latest.get("lifecycle") != prior.get("lifecycle")):
                    return False
                allowed = {"evidence.lifecycleEvidenceRef": (old_ref, new_ref),
                           "evidence.evidence." + old_ref: (prior["evidence"][old_ref], None)}
                delta = [c for c in delta if allowed.get(c["field"]) != (c["before"], c["after"])]
            if prior.get("lifecycle", {}).get("status") == "deprecated" and key[0] == "amazon-bedrock":
                delta = [c for c in delta if c != {
                    "field": "evidence.lifecycle.retirement_date", "before": None, "after": "2027-03-30"}]
            if key[:2] == ("amazon-bedrock", "default") and key[2] in {
                    "us.moonshotai.kimi-k3", "us.moonshotai.kimi-k3.1", "us.zai.glm-5.3", "us.zai.glm-5.4"}:
                # AWS guarantees a minimum retention time, without offering a TTL selector.
                card = f"amazon-bedrock-{key[2]}-runtime-refresh-2026-12-22"
                if (card not in latest["evidence"] or latest["cache"].get("evidence_ref") != card
                        or latest["cache"].get("minExplicitTtlSeconds") != 1800):
                    return False
                allowed = {"evidence.cache.evidence_ref": (prior["cache"]["evidence_ref"], card)}
                if key[2] in {"us.moonshotai.kimi-k3", "us.zai.glm-5.3"}:
                    old_ref = prior.get("lifecycleEvidenceRef")
                    if (old_ref not in prior["evidence"] or latest.get("lifecycleEvidenceRef") != card
                            or latest.get("lifecycle") != {"status": "deprecated", "retirement_date": "2027-01-30"}
                            or rows[key]["model"].get("status") != "deprecated"
                            or "access" not in latest.get("requestGuidance", {})):
                        return False
                    allowed.update({"evidence.lifecycle.status": ("active", "deprecated"),
                                    "model.status": ("active", "deprecated"),
                                    "evidence.lifecycle.retirement_date": (None, "2027-01-30"),
                                    "evidence.lifecycleEvidenceRef": (old_ref, card),
                                    "evidence.evidence." + old_ref: (prior["evidence"][old_ref], None)})
                delta = [c for c in delta if allowed.get(c["field"]) != (c["before"], c["after"])]
            if key[:2] == ("togetherai", "default") and key[2] in {"Qwen/Qwen4-Max", "Qwen/Qwen3.8-Flash"}:
                # A revised retirement date cannot restore a missing serverless deployment.
                prefix = "togetherai-" + key[2].lower().replace("/", "-")
                old_ref = prefix + "-sunset-2026-12-15"
                new_ref = prefix + "-sunset-2026-12-22"
                card = prefix + "-serverless-2026-12-22"
                if (key not in removed or rows[key]["selected"] or old_ref not in prior["evidence"]
                        or latest.get("lifecycleEvidenceRef") != new_ref or new_ref not in latest["evidence"]
                        or latest.get("lifecycle", {}).get("retirement_date") != "2027-01-04"
                        or card not in latest["evidence"]
                        or latest.get("requestGuidance", {}).get("availability", {}).get("evidence_ref") != card):
                    return False
                allowed = {"evidence.lifecycle.retirement_date": (None, "2027-01-04"),
                           "evidence.lifecycleEvidenceRef": (old_ref, new_ref),
                           "evidence.evidence." + old_ref: (prior["evidence"][old_ref], None)}
                delta = [c for c in delta if allowed.get(c["field"]) != (c["before"], c["after"])]
            if (key[:2] == ("amazon-bedrock", "responses") and key[2].startswith(("us.openai.gpt-", "global.openai.gpt-"))
                    and latest["capabilities"].get("tools_source_ref") == "amazon-bedrock-openai-responses-2026-12-18"):
                # Function calling is documented on this endpoint. No proof or profile may change.
                allowed = {
                    "evidence.capabilities.tools_source_ref": (None, "amazon-bedrock-openai-responses-2026-12-18"),
                    "evidence.capabilities.tools": (None, True), "model.capabilities.tools": (None, True),
                    "evidence.capabilities.tools_status": ("unverified", "documented"),
                    "evidence.toolCallingStatus": ("unverified", "documented"),
                }
                delta = [c for c in delta if allowed.get(c["field"]) != (c["before"], c["after"])]
            if (latest.get("reasoning", {}).get("effortBudgetExclusive") is True and key in {
                    ("alibaba", "default", "qwen4-max"),
                    ("fireworks-ai", "default", "accounts/fireworks/models/deepseek-v4p1-flash")}):
                # V1 keeps the effort list when the token budget is an alternative to effort.
                budget = latest["reasoning"].get("budgetTokens", {})
                omitted = [{"field": "model.reasoning.budgetTokens." + bound, "before": value, "after": None}
                           for bound, value in budget.items()]
                delta = [c for c in delta if c not in omitted]
            if key[0] == "anthropic" and latest["cache"].get("automaticRequiresOptIn"):
                delta = [change for change in delta if change != {
                    "field": "evidence.cache.mode", "before": "explicit", "after": "automatic_and_explicit"}]
            if (key[0] == "anthropic" and key[2] in {"claude-haiku-5-5", "claude-opus-5"}
                    and latest["reasoning"].get("toggleEffortValues") == ["low", "medium", "high"]):
                # A conditional control cannot stay unconditional in a V1 candidate.
                delta = [change for change in delta if change != {
                    "field": "model.reasoning.toggle", "before": True, "after": None}]
            if not delta or not all(is_metadata_addition(change) for change in delta):
                return False
        elif rows[key] != expected:
            return False
    return True


def compare(previous, current, client, pages, public_directory, reviews, pins):
    base, candidate, repeated, setup_review = reviews
    require(candidate == repeated, "build", "Independent reader, normalized or compressed results differ")
    require(digest(base["profiles"]) == pins["profilesSha256"], "reader",
            "Review the effective profiles produced by the new reader for the previous source")
    before, rows = draft_view(previous, base), draft_view(current, candidate)
    setup = client["setup"]
    packaged = deployments(setup, setup_review["profiles"])
    selected = {key: value for key, value in rows.items() if value["selected"]}
    published = index(pages["models"])
    proofs = index(setup["toolQualifications"])
    require(set(published) == set(packaged) and set(proofs) <= set(packaged),
            "client", "The reviewed Pages and bundled selections disagree")
    require(setup["publicationCommit"] == pins["pagesCommit"], "client", "Check the pinned Pages revision")
    providers = current["bundle"]["providers"]

    def by_id(row):
        return row["id"]

    directories = {
        "public": field_changes(index(public_directory["providers"], by_id),
                                directory(providers, selected, published_only=True)),
        "client": field_changes(index(client["directory"], by_id), directory(providers, selected)),
    }
    changed = affected(before, rows)
    connection_changes = {
        "draft": field_changes(connections(previous["bundle"]), connections(current["bundle"])),
        "setup": field_changes(connections(setup), selected_connections(current["bundle"], selected)),
    }
    source_changes = field_changes(previous["evidence"], current["evidence"])
    # The setup proposal contains no prices. Compare only fields it can carry.
    cli_candidate = {key: {k: v for k, v in row.items() if k not in ("selected", "evidence", "tariff")}
                     for key, row in selected.items()}
    for key, row in packaged.items():
        if key in proofs:
            require(row["model"].get("capabilities", {}).get("tools") is True, key,
                    "Packaged proof must match a declared tool deployment")
            row["profile"]["toolProof"] = "tool-round-trip-" + sha256("/".join(key).encode()).hexdigest()
    drift = affected(packaged, cli_candidate)
    additions = [item["deployment"] for item in drift
                 if item["changes"] == [{"field": "model.capabilities.tools", "before": None, "after": True}]]
    verified = {key for key, row in selected.items() if row["profile"]["toolProof"]}
    # Keep the historical Pages/CLI pair intact. A reviewed browser release
    # can change the display selection without authorizing setup or prices.
    candidate_digest = digest(current)
    update = pins.get("browserUpdate")
    browser_only = [list(key) for key in sorted(selected.keys() - packaged.keys())]
    removals = [list(key) for key in sorted(packaged.keys() - selected.keys())]
    if update is None:
        source_drift = (candidate_digest != digest(previous) or bool(changed or source_changes)
                        or base["normalized"] != candidate["normalized"])
        policy_drift = current["policy"] != previous["policy"]
        directory_drift = selected.keys() != published.keys() or any(directories.values())
        setup_connections_drift = bool(connection_changes["setup"])
    else:
        extra = set(map(tuple, update["additions"]))
        drafts = set(map(tuple, update.get("draftAdditions", [])))
        removed = set(map(tuple, update.get("removals", [])))
        # An addition's field diff only says "added". Pin the full snapshot,
        # including held observations, and the reader's effective profiles.
        source_drift = not (
            rows.keys() - before.keys() == extra | drafts
            and drafts.isdisjoint(selected)
            and all(("availability" if k == ("openrouter", "default", "moonshotai/kimi-k3:tee") else "access")
                    in rows[k]["evidence"].get("requestGuidance", {}) for k in drafts)
            and reviewed_existing_rows(before, rows, update)
            and previous["evidence"].items() <= current["evidence"].items()
            and reviewed_prices(previous["bundle"]["prices"], current["bundle"]["prices"], update)
            and candidate_digest == update["candidateSha256"]
            and candidate["normalized"]["sha256"] == update["normalizedSha256"]
            and digest(candidate["profiles"]) == update["profilesSha256"]
        )
        policy_drift = (current["policy"] != update["policySha256"]
                        or current["projection"] != update["projectionSha256"])
        directory_drift = (selected.keys() != (published.keys() - removed) | extra
                           or digest(directories) != update["directoryChangesSha256"])
        setup_connections_drift = digest(connection_changes["setup"]) != update["setupConnectionsSha256"]
    blockers = []
    expected = {key: packaged_features(row) for key, row in published.items()}
    actual = index(setup["features"])
    if (expected.keys() != actual.keys() or any(digest(expected[key]) != digest(actual[key]) for key in expected)
            or digest(pages) != pins["clientDirectoryProjectionSha256"]
            or setup["sourceCommit"] != pins["baselineCommit"]):
        blockers.append("Reconcile the client capability inventory with the reviewed publication.")
    if connection_changes["draft"] or setup_connections_drift:
        blockers.append("Review provider billing, destinations, authentication and discovery across all routes.")
    if source_drift:
        blockers.append("Review changed source, effective profiles, evidence and rates against the pinned baseline.")
    if current["projection"] != current["approvedProjection"] or policy_drift:
        blockers.append("Review browser selection policy and public projection.")
    if directory_drift:
        blockers.append("Reconcile the Pages selection, public directory and packaged directory.")
    # A withdrawn route keeps its original receipt in the archive. It cannot
    # qualify a replacement, even if both use the same provider and profile.
    receipts = {k: row["profile"]["toolProof"] for k, row in rows.items() if row["profile"]["toolProof"]}
    archived = {tuple(key) for key in (update or {}).get("removals", [])}
    archived_proofs = {key for key in archived & proofs.keys() & rows.keys()
                       if "availability" in rows[key]["evidence"].get("requestGuidance", {})}
    if (len(proofs) != 4 or receipts != {k: packaged[k]["profile"]["toolProof"] for k in proofs}
            or verified != proofs.keys() - archived_proofs):
        blockers.append("Requalify changed exact tool proofs.")
    existing = [item for item in drift if tuple(item["deployment"]) in packaged
                and tuple(item["deployment"]) in selected]
    declarations = [item for item in existing if item["deployment"] in additions]
    metadata_drift = [item for item in existing if item["deployment"] not in additions]
    held_declarations = (update or {}).get("heldDeclarationsSha256", pins["heldSetupChangesSha256"])
    if (digest(declarations) != held_declarations or len(additions) != len(declarations)
            or (metadata_drift and (not update or digest(metadata_drift) != update.get("heldMetadataSha256")))
            or browser_only != (update["additions"] if update else [])
            or removals != (update.get("removals", []) if update else [])):
        blockers.append("Reconcile setup drift against the held tool declarations and browser selection.")
    coverage = []
    qualification = defaultdict(Counter)
    for key, row in sorted(rows.items()):
        item = row["evidence"]
        packaged_row = packaged.get(key)
        lane = ("packaged" if row["selected"] else "removed_from_selection") if packaged_row else (
            "browser_only" if row["selected"] else "source_only")
        counts = qualification[lane]
        counts["deployments"] += 1
        counts["streamRecords"] += int(item["textStreamQualification"] == "conformance_recorded")
        counts["toolProofs"] += int(bool(row["profile"]["toolProof"]))
        counts["rateCandidates"] += int(item["priceCandidate"] == "normalized_candidate_only")
        # Separate optional editorial gaps from prerequisites for actually
        # running a model. A listed feature cannot satisfy a conformance check.
        pending = missing_controls(item["capabilities"], item["reasoning"], item["cache"])
        if not item["limits"].get("context_tokens"):
            pending.append("exactContext")
        if not item["limits"].get("max_output_tokens") and not item["limits"].get("output_by_thinking"):
            pending.append("exactMaximumOutput")
            if not {"output_label", "output_labels_by_thinking", "output_bound"}.intersection(item["limits"]):
                pending.append("publishedMaximumOutput")
        coverage.append({"deployment": list(key), "selected": row["selected"], "distribution": lane,
                         # Cache support is measured separately by missing_controls, including routed modes.
                         "unreportedCapabilities": sorted(FEATURE_SOURCE_FIELDS - {"prompt_cache"} - item["capabilities"].keys()),
                         "hasPriceObservation": bool(item["priceEvidenceRefs"]),
                         **({"billingBasis": item["billingBasis"]} if "billingBasis" in item else {}),
                         **({"requestGuidance": item["requestGuidance"]} if "requestGuidance" in item else {}),
                         "missingFacts": pending,
                         "packagedToolClaim": (packaged_row["model"].get("capabilities", {}).get("tools")
                                               if packaged_row else None),
                         "packagedToolProof": packaged_row["profile"]["toolProof"] if packaged_row else None,
                         "exclusion": None if row["selected"] else "outside_reviewed_public_selection",
                         "protocol": row["profile"]["protocol"], "preset": row["profile"]["preset"],
                         "source": item["sourceFile"], "limits": item["limits"],
                         **({"routing": item["routing"]} if "routing" in item else {}),
                         **({"toolClaim": item["toolCallingStatus"]} if "toolCalling" not in pending else {}),
                         "toolProof": row["profile"]["toolProof"],
                         "stream": item["textStreamQualification"], "price": item["priceCandidate"],
                         "tariffSha256": digest(row["tariff"]), "evidenceSha256": item["evidence"]})
    return evaluate_readiness({
        "version": 1, "revisions": {**pins, "source": setup["sourceCommit"],
            "overlay": setup["toolQualifications"], "candidate": candidate_digest, "projection": current["projection"]},
        "build": {"normalized": candidate["normalized"], "gzip": candidate["gzip"]},
        "summary": {"draft": len(rows), "pages": len(published), "setup": len(packaged),
                    "selected": len(selected), "excluded": len(rows) - len(selected),
                    "reviewedTools": sum(row["model"].get("capabilities", {}).get("tools") is True for row in packaged.values()),
                    "candidateTools": sum(row["model"].get("capabilities", {}).get("tools") is True for row in selected.values()),
                    "exactToolProofs": len(verified), "heldDeclarations": len(additions),
                    "exactTextStreams": sum(row["evidence"]["textStreamQualification"] == "conformance_recorded"
                                            for row in selected.values()),
                    "missingFacts": Counter(field for row in coverage if row["selected"] for field in row["missingFacts"]),
                    "unreportedCapabilities": Counter(field for row in coverage if row["selected"]
                                                      for field in row["unreportedCapabilities"]),
                    "allDrafts": {
                        "missingFacts": Counter(field for row in coverage for field in row["missingFacts"]),
                        "unreportedCapabilities": Counter(field for row in coverage for field in row["unreportedCapabilities"]),
                        "withoutPriceObservation": sum(not row["hasPriceObservation"] for row in coverage),
                    },
                    "rates": Counter(row["evidence"]["priceCandidate"] for row in selected.values())},
        "coverage": coverage, "qualification": qualification, "changes": changed,
        "nativeFloor": compare_native(*native_inventory(pins), selected, field_changes),
        "connectionChanges": connection_changes, "directoryChanges": directories,
        "evidenceChanges": source_changes, "setupChanges": drift, "unreviewed": blockers,
        "browserOnlyAdditions": browser_only, "browserOnlyRemovals": removals,
        "removedFromSource": [
            {"deployment": list(key),
             "packagedToolClaim": packaged[key]["model"].get("capabilities", {}).get("tools"),
             "packagedToolProof": packaged[key]["profile"]["toolProof"]}
            for key in sorted(packaged.keys() - rows.keys())
        ],
        "seed": {"status": "absent", "remedy": "Keep the client offline floor until signed seed parity is verified."},
    })


def affected_withdrawals(revocations, selection):
    """Match exact selected deployments. An upstream model may contain slashes."""
    withdrawn = {(item["kind"], item["id"]) for item in revocations}
    matches = []
    dependencies = []
    for key in sorted(index(selection)):
        scopes = [("provider", key[0]), ("route", "/".join(key[:2])), ("model", "/".join(key))]
        kinds = [kind for kind, identity in scopes if (kind, identity) in withdrawn]
        if kinds:
            matches.append({"deployment": list(key), "scopes": kinds})
        # Named routes still require the implicit base for setup. The native
        # transport additionally honors exact default-model withdrawals.
        provider, route, model = key
        if route != "default":
            default_scopes = []
            if ("route", provider + "/default") in withdrawn:
                default_scopes.append("route")
            if provider in NATIVE_PROVIDERS and ("model", provider + "/default/" + model) in withdrawn:
                default_scopes.append("model")
            if default_scopes:
                dependencies.append({"deployment": list(key), "scopes": default_scopes})
    return matches, dependencies


def compare_seed(seed, snapshot, profiles, native_models):
    def projected(bundle, resolved):
        rows = deployments(bundle, resolved)
        for row in rows.values():
            row.update(tariff=[], wireEvidence=[])
        for price in bundle["prices"]:
            rows[deployment(price)]["tariff"].append(price)
        for evidence in bundle["evidence"]:
            target = tuple(evidence["appliesTo"].split("/", 2))
            if target in rows:
                rows[target]["wireEvidence"].append(digest(evidence))
        return rows

    baseline = projected(seed["bundle"], seed["profiles"])
    selected = index(snapshot["selection"])
    draft = {k: row for k, row in projected(snapshot["bundle"], profiles).items() if k in selected}
    require(draft.keys() == selected.keys(), "seed", "Every selected deployment must resolve")
    # Do not silently discard evidence attached to a target outside the candidate release.
    unselected = [digest(row) for row in seed["bundle"]["evidence"]
                  if tuple(row["appliesTo"].split("/", 2)) not in selected]
    affected_rows, dependencies = affected_withdrawals(seed["revocations"], snapshot["selection"])
    native_withdrawals, _ = affected_withdrawals(seed["revocations"], native_models.values())
    verified_at = utc(seed["verifiedAt"])
    rate_gaps = []
    for key in sorted(native_models):
        rates = baseline.get(key, {}).get("tariff", [])
        if rates and not any(utc(price["effectiveFrom"]) <= verified_at and
                             ("effectiveUntil" not in price or verified_at < utc(price["effectiveUntil"]))
                             for price in rates):
            rate_gaps.append(list(key))
    return {"status": "verified_exchange", "identity": seed["identity"], "descriptor": seed["descriptor"],
            "affectedWithdrawals": affected_rows, "withdrawnDefaults": dependencies,
            "nativeWithdrawals": native_withdrawals, "verifiedAt": seed["verifiedAt"],
            "nativeRateGaps": rate_gaps,
            "revocations": seed["revocations"], "changes": affected(baseline, draft),
            "unselectedEvidence": unselected,
            "connectionChanges": field_changes(connections(seed["bundle"]),
                                               selected_connections(snapshot["bundle"], selected)),
            "remedy": "Check withdrawals, shipped route coverage and admissible offline prices before cutover."}


def evaluate_readiness(report):
    """Review readiness is an evidence check. Signing always requires separate approval."""
    holds = []
    if report["unreviewed"]:
        holds.append("unreviewed_changes")
    if report.get("browserOnlyAdditions"):
        holds.append("browser_only_additions")
    if report["setupChanges"]:
        holds.append("setup_mismatch")
    if report["connectionChanges"]["setup"]:
        holds.append("setup_connection_mismatch")
    native = report["nativeFloor"]
    if not native["rows"] or native["holds"]:
        holds.append("native_floor")
    seed = report["seed"]
    if seed["status"] != "verified_exchange":
        holds.append("missing_verified_seed")
    else:
        if seed["identity"]["channel"] != "stable":
            holds.append("seed_channel")
        if seed["affectedWithdrawals"]:
            holds.append("seed_withdrawals")
        if seed["withdrawnDefaults"]:
            holds.append("seed_default_withdrawals")
        if seed["nativeWithdrawals"]:
            holds.append("seed_native_withdrawals")
        if seed["nativeRateGaps"]:
            holds.append("seed_native_rate_gap")
        if seed["changes"] or seed["connectionChanges"] or seed.get("unselectedEvidence"):
            holds.append("seed_mismatch")
    summary = report["summary"]
    if summary.get("exactTextStreams") != summary["selected"]:
        holds.append("stream_coverage")
    if summary.get("exactToolProofs") is None or summary.get("exactToolProofs") != summary.get("candidateTools"):
        holds.append("tool_coverage")
    if not summary["selected"] or summary["rates"].get("normalized_candidate_only", 0) != summary["selected"]:
        holds.append("price_coverage")
    report["holds"] = holds
    report["promotion"] = "held" if holds else "ready_for_review"
    report["action"] = ("Review selection, connection, conformance, seed and price holds before updating the client."
                        if holds else "Submit the comparison for independent review. No publication is authorized.")
    return report


def recorded_sequence(directory):
    """Count both archived generations and any reserved epoch-one slots."""
    slots = []
    for path in directory.iterdir():
        if not path.name.startswith("1-"):
            continue
        number = path.name[2:]
        require(number.isascii() and number.isdecimal() and path.is_dir(),
                "metadata", "Invalid stable release slot")
        slots.append(int(number))
    require(slots and max(slots) >= 3, "metadata", "Missing stable release history")
    return max(slots)


def setup_metadata(current, client, report, sequence, metadata_evidence):
    """ADR-0229. Project reviewed setup independently from full seed qualification."""
    require(not set(report["holds"]) - {"native_floor", "missing_verified_seed", "price_coverage",
                                        "stream_coverage", "tool_coverage"},
            "metadata", "Resolve all selection, connection and review holds first")
    require(type(sequence) is int and 0 < sequence <= 2**53 - 1, "metadata", "Invalid sequence")
    require(sequence > recorded_sequence(ROOT / "releases/stable"),
            "metadata", "Choose a sequence above all recorded stable releases")
    selected = set(index(current["selection"]))
    bundle = current["bundle"]
    providers = []
    for row in bundle["providers"]:
        pairs = {(r, m) for p, r, m in selected if p == row["id"]}
        if not pairs:
            continue
        provider = {**row, "models": [model for model in row["models"]
                                     if (model.get("route", "default"), model["id"]) in pairs]}
        for field, key, allowed in (("routes", "id", {r for r, _ in pairs}),
                                    ("model_overrides", "model", {m for _, m in pairs})):
            if field in row:
                provider[field] = [item for item in row[field] if item[key] in allowed]
        providers.append(provider)
    actual = {(p["id"], m.get("route", "default"), m["id"]) for p in providers for m in p["models"]}
    require(selected and actual == selected, "metadata", "Incomplete reviewed selection")
    expected = index(client["setup"]["providers"], lambda p: p["id"])
    require(json_bytes(index(providers, lambda p: p["id"])) == json_bytes(expected),
            "metadata", "Setup differs from reviewed client")
    scopes = {"/".join(key) for key in selected}
    evidence = [row for row in metadata_evidence if row["appliesTo"] in scopes]
    require({row["appliesTo"] for row in evidence} == scopes, "metadata", "Missing deployment evidence")
    return {"schemaVersion": 1, "channel": "stable", "epoch": 1, "sequence": sequence,
            "providers": providers, "prices": [], "evidence": evidence, "changes": []}


def run(root, pins, seed=None, metadata=None, sequence=None, *, require_ready=False):
    with tempfile.TemporaryDirectory(prefix="catalog-review-") as temporary:
        directory_path = Path(temporary)
        command = prepare_contract(directory_path, pins["contractSha256"])
        client = checked_fixture("client-review-v1.json.gz", pins["clientSha256"])
        pages = checked_fixture("pages.json.gz", pins["pagesSha256"])
        public_directory = checked_fixture("providers.json", pins["providersSha256"])
        previous = checked_fixture("baseline.json.gz", pins["baselineSha256"])
        metadata_evidence = []
        current = snapshot(root, metadata_evidence=metadata_evidence)
        repeated = snapshot(root)
        require(json_bytes(current) == json_bytes(repeated), "build", "Independent draft normalizations differ")
        setup = {**current["bundle"], "providers": client["setup"]["providers"], "evidence": [], "prices": []}
        reviews = review_bundles(directory_path, command, [previous["bundle"], current["bundle"], repeated["bundle"], setup])
        report = compare(previous, current, client, pages, public_directory, reviews, pins)
        if seed:
            verified = subprocess.run([*command, "--seed", *seed], stdout=subprocess.PIPE, check=True)
            _, native = native_inventory(pins)
            report["seed"] = compare_seed(json.loads(verified.stdout), current, reviews[1]["profiles"], native)
        evaluate_readiness(report)
        if require_ready and report["promotion"] == "held":
            return report
        if metadata is not None:
            candidate = setup_metadata(current, client, report, sequence, metadata_evidence)
            review_bundles(directory_path, command, [candidate])
            with metadata.open("xb") as output:
                output.write(json_bytes(candidate))
            report["manualSetup"] = {"sha256": digest(candidate), "sequence": sequence}
        return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--seed", nargs=3, metavar=("EXCHANGE", "ROOTS", "VERSION"),
                        help="verify and compare an independently supplied offline seed against the draft")
    parser.add_argument("--require-ready", action="store_true", help="also fail for the recorded setup and verified seed gaps")
    parser.add_argument("--metadata", type=Path, help="write a new unsigned stable setup candidate")
    parser.add_argument("--sequence", type=int, help="required epoch 1 sequence for --metadata")
    args = parser.parse_args()
    if (args.metadata is None) != (args.sequence is None):
        parser.error("Supply --metadata and --sequence together")
    try:
        pins = json.loads((REVIEW / "pins.json").read_bytes(), object_pairs_hook=unique_object)
        report = run(args.source, pins, args.seed, args.metadata, args.sequence, require_ready=args.require_ready)
        print(json.dumps(report, indent=2, sort_keys=True))
        for message in report["unreviewed"]:
            print(message, file=sys.stderr)
        if args.require_ready and report["promotion"] == "held":
            print(report["action"], report["seed"]["remedy"], file=sys.stderr)
            return 1
        return int(bool(report["unreviewed"]))
    except (CatalogError, OSError, EOFError, KeyError, TypeError, ValueError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
