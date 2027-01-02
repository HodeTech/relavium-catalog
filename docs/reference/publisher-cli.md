# Publisher CLI

Run these commands from the catalog repository after [local setup](../../README.md#start-locally).
Use `pnpm --silent` to read JSON from stdout without pnpm's command banner. Test
and typecheck commands are for interactive development and CI logs.

## Command forms

Supply `--contract <directory> --contract-sha256 <approved-digest>` as the
final two option pairs for each artifact command. Obtain the contract from
the reviewed Relavium runtime build. Verify the manifest digest from the
release record before use. The directory contains the manifest, structural
JSON Schema, standalone runtime validator and positive and negative cases.

```text
pnpm --silent catalog:check-layout <source-directory>
python3 -B scripts/normalize_catalog.py <source-directory> <staging|stable> <epoch> <sequence> [--report]
python3 -B scripts/compare_catalog.py <source-directory> [--seed <offline.json> <root-pins.json> <client-version>] [--require-ready] [--metadata <new-file> --sequence <number>]
pnpm --silent catalog:pages-fixture <existing-output-directory> <immutable|keys-pointer|manifest-pointer>
pnpm --silent catalog:rotation-fixture <existing-output-directory> <baseline|immutable|keys-pointer|manifest-pointer>
pnpm --silent catalog:artifacts build <normalized.json> <output> <gzip|none> <contract-flags>
pnpm --silent catalog:artifacts pack <manifest.json> <key-sets.json> <bundle> <root-pins.json> <client-version> <output> <contract-flags>
pnpm --silent catalog:artifacts verify <offline.json> <root-pins.json> <client-version> <contract-flags>
pnpm --silent catalog:artifacts prepare <offline.json> <root-pins.json> <client-version> <output-directory> [--against <published-candidate>] <contract-flags>
pnpm --silent catalog:artifacts check-publication <offline.json> <root-pins.json> <client-version> <candidate-directory> [--against <published-candidate>] <contract-flags>
```

| Command | Action | Successful stdout |
| --- | --- | --- |
| `catalog:check-layout` | Inventories regular, portably named files and requires at least one model per provider. | One JSON object with sorted relative paths in `providers`, `models` and `evidence`. |
| `normalize_catalog.py` | Converts audited editorial facts to the v1 candidate shape. With `--report`, emits omitted prices, model limits, tool statuses and per-provider coverage. | Normalized bundle JSON or a review report. |
| `compare_catalog.py` | Checks the previous review, current draft, public selection, directories, CLI setup, built-in snapshot and optional verified seed. | One [comparison report](#compare-a-candidate-with-the-client). |
| `catalog:pages-fixture` | Verifies the checked-in synthetic staging fixture at a fixed test time and builds one cumulative site snapshot inside an existing output directory. See the [Pages rehearsal](../runbooks/rehearse-pages-delivery.md). | `site` containing the path to the publishable directory, and `phase` containing the selected deployment phase. |
| `catalog:rotation-fixture` | Verifies two checked-in generations under independent fixture roots and builds a cumulative rotation subtree. See the [rotation rehearsal](../runbooks/rehearse-pages-delivery.md#rehearse-a-key-and-generation-rotation). | `site` with the publishable subtree, `phase`, `manifest` with the announced sequence, and `keys` with the announced key version. |
| `build` | Validates the wire and runtime record semantics of pre-normalized v1 JSON and writes deterministic transfer bytes. The signer receives the resulting descriptor. | `channel`, `epoch`, `sequence`, `contractSha256` and `bundle`. |
| `pack` | Parses externally signed envelopes, joins them with the transfer bytes and verifies the resulting exchange before writing it. | Verified [generation identity](prepared-publication.md#generation-identity). |
| `verify` | Checks a complete offline exchange under the supplied public roots and current clock. | Verified generation identity. |
| `prepare` | Verifies an exchange, then creates a uniquely named candidate inside an existing output directory. | `directory` and the [receipt](prepared-publication.md#release-receipt). |
| `check-publication` | Re-verifies the exchange and compares every expected staged file and `release.json` with the re-derived bytes. | The verified receipt. |

The layout inventory reads names and file kinds. The runtime artifact validates
normalized records and cross-record evidence. The synthetic
[source tree](../../test/fixtures/example-catalog) exercises source layout. The
versioned runtime contract cases exercise normalized records and withdrawal scopes.
The [publisher compatibility gate](../../.github/workflows/catalog-checks.yml)
loads the actual validator captured from Relavium commit
`99ae82afad5cb5cfd6594d123fa70569934473ee`. Its expected manifest
digest is pinned in CI. Replace the captured module, cases, JSON Schema and
manifest together after reviewing the runtime change. The captured fixture
qualifies local CI. A production publisher compares its artifact digest with
the independently approved release record.

Normalization keeps case-sensitive provider and deployed model identifiers.
It maps rates onto one unambiguous USD scope and requires a complete,
contiguous context-tier ladder with supported meters. Compatible denominators
are converted with exact decimal arithmetic. Price periods and evidence times
use canonical UTC spellings at millisecond precision. The report holds prices
with incompatible units, out-of-range amounts or context thresholds, inexact conversions,
submillisecond timestamps, ambiguous invoice scopes, unqualified conditions
or calendar boundaries without an exact time. Source observations retain
their original quantities and timestamps. Metadata evidence with
submillisecond timestamps produces a diagnostic for the source record.
Missing numeric context and output limits stay absent. Provider evidence is
narrowed to its deployment and the report maps each resulting ID to its
editorial source. The compiler never signs or activates data. Pass its
result to `catalog:artifacts build` for the pinned runtime check.

## Prepare a manual setup update

Read the [stable release record](../../releases/stable/README.md) and
take the [channel writer](../runbooks/promote-and-recover-a-catalog.md#establish-custody-and-inputs)
before choosing a sequence. Refresh the release record, check the latest
confirmed manifest and include every in-progress promotion. In the approved
single-operator mode, run only one stable release attempt at a time, including
across separate terminals and checkouts. Keep exclusive control from sequence
selection through signing and publication. Before pausing or handing off an
attempt, record its reserved sequence and status in the shared operator release
record; reconcile that record and the origin before starting another attempt.
If exclusive control or the current record cannot be established, stop before
generating or signing a candidate. Local comparison rejects numbers at or below
recorded epoch 1 slots, but does not allocate a sequence or detect concurrent
writers. Multiple operators require a shared, atomic allocation mechanism before
this procedure can be used concurrently.
For the next update in epoch 1, use a previously unused number greater
than the recorded maximum. Check that the reviewed client matches the current
[public selection](../../curation/model-coverage.md#inventory-refresh-2027-01-01)
and allocate a new empty workspace.
Replace the placeholder below with the reconciled sequence: it must be unused
in the shared release record and local release directories, and greater than
the confirmed and reserved sequences.

```bash
review="$(mktemp -d)"
sequence=REPLACE_WITH_RECONCILED_SEQUENCE
python3 -B scripts/compare_catalog.py curation \
  --metadata "$review/setup.json" --sequence "$sequence" > "$review/comparison.json"
```

The flags are a pair. The output path must be new. The command requires
the exact public selection, a matching reviewed client setup, evidence
for every included deployment and a successful runtime contract review.
The unsigned output omits prices, unselected deployments and editorial
notes. `manualSetup.sha256` covers the JSON file including the final
newline. Use the descriptor from `catalog:artifacts build` for the
compressed transfer. Keep the full promotion holds visible in the report.
With `--require-ready`, a held comparison leaves the output path untouched.
Without it, the command can still write setup metadata when holds are limited
to `native_floor`, `missing_verified_seed`, `price_coverage`, `stream_coverage`
or `tool_coverage`. Other holds prevent the setup candidate from being written.
A metadata-only proposal cannot grant account access or qualify inference.

Review the selection, route identities, sources, withdrawals and transfer.
Use an authorized external signer and verify the exchange with the approved
stable public roots. Follow [promotion and recovery](../runbooks/promote-and-recover-a-catalog.md)
and retain the previous candidate for both `--against` checks.

## Compare a candidate with the client

Run the comparison from the catalog checkout with Python 3.11 or newer.
Keep the JSON report for review even on exit 1.

```bash
review="$(mktemp -d)"
python3 -B scripts/compare_catalog.py curation > "$review/comparison.json"
```

The comparison verifies the [pinned contract](../../test/fixtures/runtime-contract-v1/contract.json)
and all positive and negative cases before normalization. It rebuilds the draft
twice in memory, compares canonical bytes and compressed descriptors, and uses
the client's resolver to compute effective controls on every matching route.
The Linux job checks the resulting gzip descriptor against the artifact CLI
and continues to test its pinned transfer golden separately.

- `revisions` records [immutable inputs](../../test/fixtures/catalog-comparison-v1/pins.json),
  the setup source, per-deployment qualification overlays and current content
  digests. The CLI's local directory cites an earlier projection. Its counts
  include unpublished drafts. Public directory counts cover published rows only.
- `coverage` covers every deployment. Compare exact model spelling on the same
  provider and route. An omitted route means `default`. Inspect each exclusion,
  limit, stream and tool status, evidence digest and normalized rate or hold.
  `missingFacts` lists the open source questions on each deployment and
  totals them for the public selection in `summary`. A missing exact output
  count can still have a rounded provider label. Only a recorded tool round
  trip contributes an exact proof. Full promotion requires a visible text
  stream for every selected route and a matching proof for every runtime
  tool declaration. The corresponding holds are `stream_coverage` and
  `tool_coverage`. Short account checks cannot satisfy either requirement.
  `distribution` distinguishes `packaged`, `browser_only`, `source_only`
  and any packaged row `removed_from_selection`. Compare `packagedToolClaim`
  and `packagedToolProof` with the current source claims. `qualification`
  counts source records by distribution. A stream record, tool proof and
  rate candidate each cover a different question. None authorizes a send.
  `removedFromSource` retains the packaged claim and proof when the entire
  source record disappears. Compare `browserOnlyAdditions` and
  `browserOnlyRemovals` against the review pins. Both describe the browser
  selection relative to the packaged setup.
- `changes` identifies the affected deployments, display or runtime fields
  and dependent proofs against the previous draft. `setupChanges` compares
  the published selection against the packaged setup. `connectionChanges`
  also compares billing eligibility, default and named destinations, model
  overrides and discovery even on routes with no models. Review the same
  section under `seed` before retiring offline coverage. A billing policy
  change affects every deployment of that provider. `directoryChanges`
  and `evidenceChanges` show independent drift. A V1 model override applies
  across every matching route. Requalify all affected deployments.
- `nativeFloor.rows` starts from every built-in model shipped by the pinned
  client. Filter by `starter` for first-run defaults. `absent` means the pair
  has no public match. `named_only` lists alternative protocols and routes.
  A named Responses price cannot cover Chat Completions on `default`.
  For each matching default, inspect recipient, bounds, reasoning and
  meter changes. Compare the effective preset and its resolved settings
  after all overrides, including when a generic preset was inferred.
  `snapshotControls` gives the native request restrictions. An empty
  native reasoning descriptor still means the model can reason.
  Explicit capability restrictions enter review even when
  the native snapshot has no corresponding parameter. A missing fact stays
  unknown except for the client's documented request and reasoning defaults.
  `snapshotRates` and comparable `candidateRates` use integer
  microcents per million tokens. Omitted meters remain absent. Non-flat,
  bounded and conditional prices, including UTC time rules, require review.
  Counts under `holds` overlap.
  A row without a hold still needs independent operation and billing evidence.
- `seed.status` defaults to `absent`. Supply `--seed` with an independently
  authorized exchange, trusted root file and reader version for a verified
  generation, withdrawals and field comparison with the draft. Verification
  uses the current clock and the same policy as `verify`. A synthetic staging
  exchange cannot establish shipped offline price coverage.

Exit 0 reproduces the reviewed comparison, including any pinned holds.
Exit 1 means review is required. Exit 2 means a fixture, source, exchange
or build check failed. The current [reviewed selection](../../curation/model-coverage.md#inventory-refresh-2027-01-01)
covers 194 of 242 deployments. The pinned client and browser share 131.
The browser policy pins the stable setup generation and compressed bundle
digest. The browser uses only exact route membership. Each setup update
requires a new review of the generation, digest and browser selection.
The [full review](model-coverage-2027-01-01.md)
lists 19 selected routes with missing reasoning controls, nine with
open tool support and 21 without a confirmed cache mode. The 49 questions
affect 37 deployments. The `requestGuidance` field carries source-linked
request notes separately from the remaining gaps. The `billingBasis`
field distinguishes plan credits and developer access when the provider
offers no applicable tariff. Both fields stay outside the runtime model.
`missingFacts` includes `reasoningControls` for
support announcements that supply no usable setting. A confirmed absence
of a parameter counts as a resolved fact.
Use `summary.allDrafts` for counts across all 242 records. Each `coverage`
row includes `missingFacts`, `unreportedCapabilities` and `hasPriceObservation`.
An explicit negative capability is recorded. A missing tool declaration
omits `toolClaim` and adds `toolCalling` to `missingFacts`. A shared context
constraint resolves `publishedMaximumOutput` while leaving `exactMaximumOutput`
open. Twelve selected routes lack both a shared constraint and an output
cap, including six with a default visible answer budget. The field
`default_visible_output_tokens` is excluded from the runtime limits.
Prefix-hit examples require an exact model and route citation with a
source hash. An example alone leaves `cacheMode` open.
The optional `routing` object records active OpenRouter endpoint counts,
context range and evidence. It stays outside the client payload.
The comparison pins three excluded routes in `draftAdditions`. Direct
Savant 1.5 and Grok 5 Beta require sources under `requestGuidance.access`. The archived
OpenRouter Kimi K3 TEE route requires `requestGuidance.availability`.
Fourteen selected routes also have account requirements.
Ten Responses routes document JSON Schema on non-streaming requests in
`requestGuidance.structuredOutput`. The citation must cover that exact model
and route. An explicit cache retention floor (`minExplicitTtlSeconds`)
cannot be combined with a selector. The `output_labels_by_thinking` pair
preserves shorthand for each mode. Only exact counts qualify for numeric limits.
The optional `requestGuidance.outputBudget` note requires a shared context
window and hashed documentation for the route. It sets no runtime limit.
Sixty-three additions and seven removals hold setup generation until the client
is reconciled. Filtering out two archived EVREN overrides triggers the
setup connection hold. Source provider settings remain unchanged.
The comparison checks all four original tool receipts, including the archived
Gemma 4 31B receipt. Three selected routes retain both tool and stream proofs.
The comparison retains 27 normalized rate candidates in the selection.
It permits withdrawal of the two expired DeepInfra candidates in
`withdrawnPriceCandidates`. All other candidate rates must match the pinned
baseline. Replacement quotes remain inspection-only. The native inventory, verified recovery seed and rate
coverage remain separate promotion requirements.

The `--require-ready` check exits 1 while any item appears in `holds`.
A comparison is `ready_for_review` only with no unreviewed changes, browser-only
additions or setup changes (including connection-only drift), a matching verified
`stable` seed, a reconciled native inventory and a nonempty selection with
a normalized rate candidate for each row. `native_floor` protects the
existing offline inventory even if every selected row has a rate.
`seed_native_withdrawals` covers every shipped default, including unlisted
models. `seed_native_rate_gap` records candidate schedules with no current
period at `seed.verifiedAt`, using the verifier's clock and an exclusive
end time. Inspect `nativeWithdrawals` and `nativeRateGaps` under `seed`.
`seed_channel` holds rehearsals. `seed_withdrawals` points to
`seed.affectedWithdrawals` for selected deployments under a withdrawn provider,
route or exact model. `seed_default_withdrawals` points to `seed.withdrawnDefaults`
for named deployments that depend on the implicit default for setup or on
a native default model for execution. Check the native provider set against
the client when updating pins. Inspect `seed.revocations` for other
withdrawals, including earlier releases. Independent review checks
withdrawal scope, actual tariffs, shipped routes and production ownership. Keep the CLI
setup and offline price floor unchanged. The comparison cannot authorize
signing or publication.

### Reproduce the pinned inputs

1. Follow the [contract build](../tutorials/rehearse-a-catalog-release.md#build-a-contract-qualified-fixture)
   twice on the pinned Relavium revision. Compare all files byte for byte.
   Reproduce the historical validator and `client-review-v1.json` at
   `clientCommit`. Reproduce `native-review-v1.json` at `nativeCommit` with
   the same export command. All three use gzip for fixture storage. Verify
   the expanded digests including `nativeSha256`. The two JSON files supply
   review inputs only. The first contains the packaged setup and local
   directory. The second carries native defaults, wire metadata, controls,
   token bounds and the shipped snapshot rates. Review both exports
   together when either client inventory changes.
2. At `pagesCommit`, [build the reviewed browser](catalog-browser.md#deploy-the-public-preview)
   in a fresh directory. Compare `providers.json` and the single
   `assets/*/catalog.json` with the expanded `providersSha256` and `pagesSha256`
   digests. The `pages.json.gz` fixture represents this build. The pins
   make no assertion about which version is live.
3. Point `source` at the pinned baseline commit's clean curation directory.
   The following command recreates the expanded draft fixture in scratch
   space. Compare it with the retained snapshot.

```bash
PYTHONPATH=scripts python3 -B - "$source" > "$review/baseline.json" <<'PYTHON'
import sys
from pathlib import Path
from compare_catalog import json_bytes, snapshot
sys.stdout.buffer.write(json_bytes(snapshot(Path(sys.argv[1]))))
PYTHON
gzip -dc test/fixtures/catalog-comparison-v1/baseline.json.gz | cmp - "$review/baseline.json"
```

The optional `browserUpdate` pins identify exact provider, route and model
tuples for `additions`, `removals`, `quoteUpdates`, `withdrawnPriceCandidates`
and `draftClaims`.
They cover the full candidate snapshot
(`revisions.candidate`), the normalized bundle (`build.normalized.sha256`),
the public projection (`revisions.projection`), the candidate reader profiles,
the parsed browser policy, `directoryChanges` and `connectionChanges.setup`.
Use `compare_catalog.digest` for the last four. Removals change selection
only. A quote update can extend inspection-only price evidence and change
the observation digest. For rows outside both selections, `draftClaims`
may add previously unreported video input, parallel tool calls or structured
output with advertised evidence. The review preserves prior evidence and
provider connections. The pinned metadata changes include exact Fireworks
context windows. Price withdrawals must match the two approved DeepInfra
IDs, with replacement observations on each route. The comparison rejects
additions or changes to any remaining normalized tariff.
The [transition test](../../scripts/test_catalog_compare.py) retains the
[1/3 comparison](../../test/fixtures/catalog-comparison-v1/1-3/pins.json)
and checks its proposed client, source and browser digests against the
current baseline pins. It also reproduces the archived 1/4 projection
using the retained browser, public directory, source and client fixtures.
The current comparison checks the candidate and holds manual setup generation.
The native snapshot and contract remain unchanged.

Review source, profile, selection, display and price changes independently
before updating fixtures, the contract digest in CI or the held set digest.
The profile and held set digests cover the reader's previous-source
profiles and the ordered `setupChanges` for retained packaged deployments
using the same `json_bytes` encoding. The publisher retains the comparison and source evidence. Stable
custodians, a backup, source-use clearance, origin qualification and the
operating trial remain open under the [integration prerequisites](../README.md#integration-prerequisites).

## Input files

| Input | Expected contents |
| --- | --- |
| `normalized.json` | UTF-8 JSON containing a v1 bundle payload. Use the same array order for byte-identical builds. |
| `manifest.json` | One DSSE envelope whose authenticated manifest binds the requested channel, generation and exact bundle descriptor. |
| `key-sets.json` | A JSON array of root-authorized DSSE key-set envelopes in increasing version order. The current implementation starts at version 1 and admits up to 32 members. |
| `bundle` | The exact transfer bytes referred to by the manifest. Keep gzip bytes compressed through packing. |
| `root-pins.json` | A JSON object with `channel` and `publicRoots`. The channel is `staging` or `stable`. Supply exactly three distinct Ed25519 public roots as base64 strings. Each decodes to 32 bytes. |
| `client-version` | The SemVer of the client whose compatibility is being checked, for example `0.2.0`. A signed manifest may set a minimum. |
| `offline.json` | The v1 offline exchange carrying the signed manifest, key chain and base64 transfer bytes. |
| `published-candidate` | The operator-controlled candidate retained from the last confirmed publication of the same channel. See [baseline handling](prepared-publication.md#baseline-handling). |

Obtain public roots through trusted channel configuration. The
[fixture roots](../../test/fixtures/signed-v1/roots.json) belong to the synthetic
fixture. The `catalog:artifacts` verification commands use the current wall clock.
The unit tests inject a known clock for reproducible fixture verification.
Consult the [signed wire contract](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/signed-model-catalog.md#wire-payloads-and-bounds)
for fields, byte ceilings, timestamp rules and signature thresholds.

## Outputs and filesystem behavior

- `bundle` in the build output contains `sha256`, `bytes`, `expandedBytes`,
  `compression` and `payloadSchemaVersion`. The hash and `bytes` refer to
  the produced transfer file.
- `build` and `pack` require an existing output parent and an unused output
  filename. `prepare` requires an existing output directory, then creates a
  unique child for each successful call. Use an operator-controlled filesystem
  that supports hard links for output creation.
- `none` emits deterministic JSON bytes with sorted object keys. `gzip` uses
  those JSON bytes and normalizes the gzip timestamp and producer OS header.
  Deflate bytes can differ between Node and zlib builds. Every test run checks
  the decoded JSON and the reported digest of the actual transfer bytes. The
  [catalog CI](../../.github/workflows/catalog-checks.yml) uses Linux x64 and
  an exact Node release to check the reference gzip transfer digest. Qualify
  and pin the production producer before signing. Preserve the original
  compressed bytes for later promotion and recovery.
- `verify` and `check-publication` read local files. `check-publication`
  re-derives the expected file list from authenticated inputs. Use that list
  when selecting files for upload.

## Verification scope

`pack` and `verify` apply the floor and sequence jump limit from the signed
key set without prior channel state. `prepare` and `check-publication` accept
`--against` to apply those checks relative to an already admitted generation. Within one epoch the candidate
carries every previously published withdrawal scope. Only a root-authorized
new epoch can reset that scope set after the replacement generation is verified.
For a long-running channel, the current `pack` command can reject an otherwise
valid advance beyond its bootstrap window. Such a release needs an already
assembled signed exchange and the last confirmed candidate for preparation.
Baseline-aware packing and recovery from a newer trusted checkpoint remain
integration work.

The commands establish wire integrity and validate bundle records with the
pinned runtime artifact. Production source qualification, protected signing,
live origin readback and runtime installation have their own [integration prerequisites](../README.md#integration-prerequisites).

## Exit status and diagnostics

Success exits `0`. The layout command exits `2` on incorrect usage and `1`
on a known layout error. Artifact commands exit `1` on usage, file or
verification failures. Check the exit status before consuming stdout. Known
errors appear on stderr. The artifact CLI uses a generic diagnostic for
unexpected filesystem errors.

| Diagnostic | What to check |
| --- | --- |
| `unknown-provider` | Match the name of the model directory to a provider filename. |
| `provider-without-models` | Add a model record under `models/<provider-id>/` or move the provider back to the intake queue. |
| `not-a-directory`, `unreadable-directory` or `invalid-entry` | Check the source root, file kind and portable filename rules in the [contribution runbook](../runbooks/contribute-catalog-data.md#source-layout). |
| `Signature threshold not met` or channel mismatch | Check the independently supplied pins, signed channel, key chain and signer authorization. |
| `Client upgrade required` | Compare the inspected client's version to the signed minimum. |
| Manifest or key set expiry | Check UTC time and the validity of the signed inputs. Use a current authorized exchange for live checks. |
| `Bundle transfer integrity failure` | Match the exact transfer bytes, length and encoding to the signed descriptor. |
| Sequence rollback, conflict or jump failure | Check the candidate's channel state and the last confirmed publication. Use `--against` where supported. |
| `Runtime contract manifest digest mismatch` or `Runtime contract asset digest mismatch` | Correlate the trusted release record and all contract files before proceeding. |
| `Catalog records failed runtime contract validation` | Check exact deployment references, provenance and the normalization contract before rebuilding. |
| `Output already exists` | Choose an unused output filename. Keep the previously written artifact for comparison or review. |
| `Staged publication is missing or differs at …` | Recreate the candidate from trusted inputs on a local controlled path and check it again. Use the recovery runbook if files reached an origin. |
| `Previous immutable asset is missing or differs at …` | Check the retained prior candidate and reuse the exact previously published envelopes. Reconcile any partial promotion at the origin. |
