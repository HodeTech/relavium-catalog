# Rehearse static delivery on GitHub Pages

Use GitHub Pages to exercise public delivery of synthetic signed catalog
artifacts. The site contains a labeled landing page and a `/fixture/`
subtree. Its `v1/` paths are relative to that subtree. Production client
trust, domain, signer and acceptance follow [the operating
runbook](https://github.com/HodeTech/Relavium/blob/development/docs/runbooks/operate-the-model-catalog.md).

## Build the site snapshots

Run the following from a clean, reviewed catalog source commit. The command prints JSON
with the exact `site` directory to publish. Each invocation creates a separate
directory beneath the supplied parent. It verifies the checked-in fixture at
its fixed test time before deriving any published file.

```bash
rehearsal="$(mktemp -d)"
pnpm --silent catalog:pages-fixture "$rehearsal" immutable
pnpm --silent catalog:pages-fixture "$rehearsal" keys-pointer
pnpm --silent catalog:pages-fixture "$rehearsal" manifest-pointer
```

Configure Pages to publish from `codex/catalog-pages-fixture` at `/ (root)`.
Start this branch from an independent root commit and use only the generated
`site/` contents, including `.nojekyll`. Before pushing, use
`git ls-tree -r <candidate-commit>` to verify that every entry is an expected
regular file with mode `100644`. Compare the bytes of each staged blob with
its generated file using `git show <candidate-commit>:<path>` and `cmp`.
The generated tree keeps source, curation, fixture pins, offline exchange
and release receipts outside the site. The unsigned gzip probe lives outside
the signed `v1/` tree.

## Publish in order and read back

| Deployment | `keys/latest.json` | `manifest.json` |
| --- | --- | --- |
| `immutable` | Direct `404` | Direct `404` |
| `keys-pointer` | Direct `200` and byte match with the numbered key set | Direct `404` |
| `manifest-pointer` | Direct `200` and byte match with the numbered key set | Direct `200` and byte match with the immutable snapshot |

For each phase, match the successful Pages deployment to the pushed commit.
Recheck the phase-specific landing page, bundle, numbered key set, immutable
manifest and gzip probe against the local bytes and record their response
headers. Inspect cache directives separately from validators. On the final
deployment, make a conditional GET using the actual pointer ETag whenever the
host supplies one. A `304` alone cannot establish the revalidation policy.

Pages deploys full site snapshots. Retain the immutable files in every
snapshot. Wait for public readback after each deployment before publishing
the next one. A missing file is verified by its HTTP status, and a successful
file must match its local bytes.

For example, substitute the reported `site` directory and the HTTPS Pages URL.
The command keeps the response headers and the raw body separate, and leaves
redirects unfollowed. Request identity content encoding even when the asset
is itself gzip.

```bash
asset="fixture/v1/staging/manifest.json"
readback="$(mktemp -d "$rehearsal/readback.XXXXXX")" &&
status="$(curl --disable --proto '=https' --silent --show-error --fail --max-time 20 \
  --header 'Accept-Encoding: identity' \
  --dump-header "$readback/headers" --output "$readback/body" \
  --write-out '%{http_code}' "$pages_url/$asset")" &&
  test "$status" = 200 && cmp "$site/$asset" "$readback/body"
```

Repeat for the other public assets and for `fixture/probe.json.gz`. Require a
direct `200` for present paths. Compare response content types, encodings and
cache directives with the [distribution
contract](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/signed-model-catalog.md#distribution-contract)
and [prepared publication format](../reference/prepared-publication.md#ordered-delivery).
For a `404` or `304` probe, keep the same HTTPS and curl configuration flags,
omit `--fail`, capture fresh headers, and compare the status to the single
expected value.
For `If-None-Match`, pass the exact ETag as returned, including its quotes.

## Interpret the results

Record the site deployment and probe UTC times, branch commit, network,
HTTP status, ETag, Cache-Control, Content-Type, Content-Encoding and byte
comparison. Repeat on independent networks before using observations as
regional evidence. Qualify a second signed generation, mixed cache state,
forward correction and recovery through the Relavium client before
considering a production deployment.

Pages has its own public publishing and usage constraints. Confirm that
the proposed production use is eligible and that the serving policy can
distinguish immutable assets from revalidated pointers. A successful fixture
rehearsal only qualifies the behaviors that were measured. [GitHub Pages
publishing sources](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
· [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)

## First hosted rehearsal — 2026-12-06

The [public fixture site](https://hodetech.github.io/relavium-catalog/) served
the three snapshots below. The deployments used the signed synthetic fixture
at staging epoch 1, sequence 1. The corresponding source commit was `e872a77`.
All probes in this record used one network.

| Stage | Pages deployment | HTTPS readback (UTC) | Keys and manifest pointer status |
| --- | --- | --- | --- |
| Immutable | [`e2112a3`](https://github.com/HodeTech/relavium-catalog/actions/runs/47656971130) | 13:47:26 | `404`, `404` |
| Keys pointer | [`028bb32`](https://github.com/HodeTech/relavium-catalog/actions/runs/47657036183) | 13:48:17 | `200`, `404` |
| Manifest pointer | [`3ca0b25`](https://github.com/HodeTech/relavium-catalog/actions/runs/47657121573) | 13:49:17 | `200`, `200` |

Every expected file returned direct `200` with matching bytes. The JSON
objects served as `application/json` and the 57-byte gzip probe served as
`application/gzip` with identity HTTP encoding. The immutable assets stayed
available throughout. Stable paths and fixture roots returned `404`.

Both pointer ETags returned `304` on the conditional probe. All successful
assets, including the pointers and their conditional responses, used
`Cache-Control: max-age=600`. That policy leaves both pointers fresh for ten
minutes without revalidation and fails the production requirement to give
mutable pointers and immutable assets distinct policies. The test site
remains available for transport checks. Production qualification still needs
controlled caching, a second signed generation, recovery and installed-client
verification on independent networks.

## Rehearse a key and generation rotation

The rotation rehearsal uses an independent synthetic trust chain under
`/rotation-fixture/`. Preserve the existing `/fixture/` files in each Pages
snapshot. Generate and publish only the reported rotation subtree. The
bundled fixture roots, offline exchanges and local receipts stay in the
operator's source checkout or scratch directory.

```bash
rotation="$(mktemp -d)"
pnpm --silent catalog:rotation-fixture "$rotation" baseline
pnpm --silent catalog:rotation-fixture "$rotation" immutable
pnpm --silent catalog:rotation-fixture "$rotation" keys-pointer
pnpm --silent catalog:rotation-fixture "$rotation" manifest-pointer
```

| Snapshot | Key pointer | Manifest pointer | Immutable assets |
| --- | --- | --- | --- |
| `baseline` | 1 | 1 | First generation and key set |
| `immutable` | 1 | 1 | Both generations and numbered key sets |
| `keys-pointer` | 2 | 1 | Both generations and numbered key sets |
| `manifest-pointer` | 2 | 2 | Both generations and numbered key sets |

At each step, match the Pages deployment to its source commit and repeat
[public readback](#publish-in-order-and-read-back) with `pages_url` set to the
public site URL followed by `/rotation-fixture`. Set `site` to the generated
rotation subtree, set `rehearsal="$rotation"` for the readback scratch files,
and keep `asset` relative to the subtree, for example
`v1/staging/manifest.json`. At `baseline`, compare only the first immutable
snapshot, key set and bundle, and confirm the second generation's immutable
paths return `404`. In the remaining snapshots, compare both generations'
immutable files, including the gzip object. Verify both pointers in every
snapshot. The gzip object must arrive with identity HTTP content encoding. At
`keys-pointer`, the previous signer stays authorized so generation 1 remains
verifiable with key set 2. Measure conditional and ordinary requests using
the received ETags. Record any stale result and confirm the current view with
a revalidation request before advancing.

Record the original Pages commit before the rotation. Before each push, use
`git ls-tree -r <candidate-commit>` and exact blob comparisons. Require every
path and blob outside `rotation-fixture/` to match that original commit.
Inside `rotation-fixture/`, require the exact generated inventory and bytes
for the current phase, including the retained immutable objects. Publish
snapshots in table order.

Run the local test below to exercise an old key pointer meeting a new
manifest, rollback with current keys, and replacement of a missing gzip
object with its original bytes. The installed-client recovery and production
cache qualification follow the product acceptance runbook.

```bash
pnpm exec node --experimental-strip-types --test scripts/build-rotation-fixture.test.ts
```

## Hosted rotation results — 2026-12-06

The [public rotation subtree](https://hodetech.github.io/relavium-catalog/rotation-fixture/)
was deployed in four snapshots from fixture builder commit `e236c1c`.
The original Pages branch snapshot was `3ca0b25`. Its eight files had identical
Git blobs in all four deployments. The live original manifest still matched
its original bytes after the rotation.

| Snapshot | Pages deployment | HTTPS readback (UTC) | Verified key version / sequence |
| --- | --- | --- | --- |
| Baseline | [`0ed3022`](https://github.com/HodeTech/relavium-catalog/actions/runs/47663914885) | 14:57:50 | 1 / 1 |
| Immutable files | [`7e1b87b`](https://github.com/HodeTech/relavium-catalog/actions/runs/47663961664) | 14:58:20 | 1 / 1 |
| Keys pointer | [`9d4ea9e`](https://github.com/HodeTech/relavium-catalog/actions/runs/47664009944) | 14:58:45 | 2 / 1 |
| Manifest pointer | [`b4084e1`](https://github.com/HodeTech/relavium-catalog/actions/runs/47664049235) | 14:59:15 | 2 / 2 |

Each expected HTTPS response matched the local snapshot byte for byte. The
signed gzip object arrived as `application/gzip` with identity content
encoding. Public requests for fixture roots, offline exchanges and the receipt
returned `404`. Both pointer validators returned `304` during each probe.
The artifact verifier authenticated the four downloaded views in order against
the previous watermark. After installing that last watermark in the verifier
test policy, the older manifest with current keys failed sequence rollback
validation.

All live reads in this rehearsal used one network. The ordinary reads showed
the expected views. Pages still returned `Cache-Control: max-age=600` for
mutable and immutable paths alike, so the result confirms staged transport
and signature behavior. Production cache control and recovery in an
installed Relavium client remain separate acceptance gates.
