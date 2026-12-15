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
from catalog_prices import CatalogError, audit_source, read_record, require, unique_object, utc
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
        # Include approved numeric limit sources. Editorial labels and
        # prices are outside this exchange, including their evidence.
        for model in browser["models"]:
            scope = "/".join(deployment(model))
            for kind, field in (("context", "context_tokens"), ("output", "max_output_tokens")):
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
        metadata_evidence.extend(selected.values())
    rows = index(report["deploymentInventory"])
    for path, provider, model, route, raw in models:
        item = rows[provider, route, model]
        references = set(report["metadataEvidenceRefs"]["/".join((provider, route, model))].values())
        references.update(item["priceEvidenceRefs"])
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
    result = {name: row[name] for name in ("provider", "route", "id")}
    result["prices"] = row["prices"]
    if "pricingIncomplete" in row:
        result["pricingIncomplete"] = row["pricingIncomplete"]
    if "context_label" in row["limits"]:
        result["contextLabel"] = row["limits"]["context_label"]
    result.update(tools=row["toolCalling"]["status"], reasoning=row["reasoning"]["status"],
                  cache=row["cache"]["mode"])
    for section, keys in (("capabilities", ("streaming", "vision", "videoInput", "audioInput", "structuredOutput")),
                          ("reasoning", ("effortValues", "effortForwarded", "effortAliases", "toggle"))):
        result.update({key: row[section][key] for key in keys if key in row[section]})
    return result


def selected_connections(bundle, selected):
    result = connections(bundle, {key[0] for key in selected})
    for provider, value in result.items():
        routes = {key[1] for key in selected if key[0] == provider}
        models = {key[2] for key in selected if key[0] == provider}
        value["routes"] = {k: v for k, v in value["routes"].items() if k == "default" or k in routes}
        value["overrides"] = {k: v for k, v in value["overrides"].items() if k in models}
    return result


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
    # can add display rows without authorizing new setup routes or prices.
    candidate_digest = digest(current)
    update = pins.get("browserUpdate")
    browser_only = [list(key) for key in sorted(selected.keys() - packaged.keys())]
    if update is None:
        source_drift = (candidate_digest != digest(previous) or bool(changed or source_changes)
                        or base["normalized"] != candidate["normalized"])
        policy_drift = current["policy"] != previous["policy"]
        directory_drift = selected.keys() != published.keys() or any(directories.values())
        setup_connections_drift = bool(connection_changes["setup"])
    else:
        extra = set(map(tuple, update["additions"]))
        # An addition's field diff only says "added". Pin the full snapshot,
        # including held observations, and the reader's effective profiles.
        source_drift = not (
            extra and rows.keys() - before.keys() == extra
            and all(rows.get(key) == value for key, value in before.items())
            and current["bundle"]["prices"] == previous["bundle"]["prices"]
            and candidate_digest == update["candidateSha256"]
            and candidate["normalized"]["sha256"] == update["normalizedSha256"]
            and digest(candidate["profiles"]) == update["profilesSha256"]
        )
        policy_drift = (current["policy"] != update["policySha256"]
                        or current["projection"] != update["projectionSha256"])
        directory_drift = (selected.keys() != published.keys() | extra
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
    if verified != proofs.keys() or len(verified) != 4:
        blockers.append("Requalify changed exact tool proofs.")
    existing = [item for item in drift if tuple(item["deployment"]) in packaged]
    if (digest(existing) != pins["heldSetupChangesSha256"] or len(additions) != len(existing)
            or browser_only != (update["additions"] if update else [])):
        blockers.append("Reconcile setup drift against the held tool declarations and browser additions.")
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
        coverage.append({"deployment": list(key), "selected": row["selected"], "distribution": lane,
                         "packagedToolClaim": (packaged_row["model"].get("capabilities", {}).get("tools")
                                               if packaged_row else None),
                         "packagedToolProof": packaged_row["profile"]["toolProof"] if packaged_row else None,
                         "exclusion": None if row["selected"] else "outside_reviewed_public_selection",
                         "protocol": row["profile"]["protocol"], "preset": row["profile"]["preset"],
                         "source": item["sourceFile"], "limits": item["limits"],
                         "toolClaim": item["toolCallingStatus"], "toolProof": row["profile"]["toolProof"],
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
                    "rates": Counter(row["evidence"]["priceCandidate"] for row in selected.values())},
        "coverage": coverage, "qualification": qualification, "changes": changed,
        "nativeFloor": compare_native(*native_inventory(pins), selected, field_changes),
        "connectionChanges": connection_changes, "directoryChanges": directories,
        "evidenceChanges": source_changes, "setupChanges": drift, "unreviewed": blockers,
        "browserOnlyAdditions": browser_only,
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
    if not summary["selected"] or summary["rates"].get("normalized_candidate_only", 0) != summary["selected"]:
        holds.append("price_coverage")
    report["holds"] = holds
    report["promotion"] = "held" if holds else "ready_for_review"
    report["action"] = ("Review the listed changes, seed and price holds before updating the client."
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
    require(not set(report["holds"]) - {"native_floor", "missing_verified_seed", "price_coverage"},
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
