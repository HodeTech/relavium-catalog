# Relavium Catalog

Publisher repository for Relavium's provider, model, rate and evidence records.
The Relavium client repository owns the versioned catalog schema and client
verification rules.

## Source layout

| Path | Record |
| --- | --- |
| providers/<provider>.toml | Provider definition |
| models/<provider>/<file-id>.toml | Model and dated rate records |
| evidence/<id>.json | Attributable source observation |

Use portable filenames. Keep the exact model id inside its record. The example
set under test/fixtures/example-catalog contains synthetic data.

## Local checks

Install with pnpm and run:

    pnpm install --frozen-lockfile
    pnpm typecheck
    pnpm test
    pnpm catalog:check-layout test/fixtures/example-catalog

The layout command lists relative record paths in a stable order. It checks
file kinds, names and provider parent directories without reading record
contents. Record schema validation, catalog packaging and publishing are
separate operations.

## Offline artifacts

The artifact tools run against pre-normalized version 1 JSON. The shared
Relavium schema artifact will supply provider and rate semantics at
integration. These tools exercise the wire envelope and generation checks.

    pnpm catalog:artifacts build test/fixtures/signed-v1/source.json ./dist.json none
    pnpm catalog:artifacts pack <manifest.json> <key-sets.json> <bundle> <root-pins.json> <client-version> <output>
    pnpm catalog:artifacts verify <offline.json> <root-pins.json> <client-version>

The build command writes the immutable bytes and prints the manifest's
bundle descriptor. For reproducible gzip publication, qualify and pin the
Node and zlib producer together. The gzip golden detects compressor drift.
Building and packing require an output filesystem supporting hard links for
atomic, no-overwrite publication. Packing takes externally signed envelopes and verifies the
complete exchange under separately supplied public pins before writing it.
The verify command reports the generation and trust digests. Runtime storage
and the live update client will own the durable watermark. Unit tests inject
the clock and an admitted watermark to exercise revocation and rollback.
This fixture path validates up to 32 key sets from version 1. Recovery from a
newer trusted checkpoint belongs to client integration.

The fixed staging fixture was generated with Python's Ed25519 library and
an independent DSSE encoding. It contains only synthetic catalog data,
public roots, and signatures. Its validity window is checked against a
fixed clock in the test suite.

## Prepare a static publication candidate

Use a signed exchange and the channel's separately trusted public roots.
Pass an existing operator-controlled local directory on a filesystem with
hard-link support. Keep the candidate and its parent under that same
control until consumption. The command creates a unique
candidate subdirectory and reports its path as `directory` in JSON.

    pnpm --silent catalog:artifacts prepare <offline.json> <root-pins.json> <client-version> <output-directory> [--against <published-candidate>]
    pnpm --silent catalog:artifacts check-publication <offline.json> <root-pins.json> <client-version> <candidate-directory> [--against <published-candidate>]

`release.json` is written last and records the verified generation and the
path, SHA-256, byte count, content type and cache policy for every asset.
`check-publication` verifies the source again with the current clock and checks
every prepared file against it. Use only files listed in the verified receipt.
Candidates and receipts are local. An operator can regenerate a candidate
from the same signed exchange to obtain identical receipt and asset bytes.
For an existing channel, pass the securely retained candidate corresponding
to the last confirmed publication with `--against`. Both commands use its
receipt as the trusted channel baseline for rollback, equivocation and
sequence bounds. They compare the historical key-set assets and any reused
snapshot path byte for byte. Carry forward the exact previously published
envelopes when assembling a new exchange. A channel's first publication
uses the root-authorized bootstrap bounds.

| Order | Candidate directory | Publication action |
| --- | --- | --- |
| 1 | `immutable/` | Serve the content-addressed bundle, versioned key sets and snapshot manifest at their `v1/` paths. Verify exact bytes at the receiving origin before advancing. |
| 2 | `keys-pointer/` | Update the channel's `keys/latest.json` using revalidation. Verify the served pointer and key-set bytes before advancing. |
| 3 | `manifest-pointer/` | Update the channel's `manifest.json` using revalidation. Verify the served pointer and signed generation. |

The three directories identify upload order. Their names and `release.json`
are local metadata outside the public paths. Serve a `.json.gz` bundle as
the exact stored gzip asset with identity HTTP content encoding. Existing
immutable paths must retain their original bytes. A different object at
an existing immutable path blocks promotion.

Protected publication must compare the candidate with the current channel
state and verify it through the Relavium client. After a partial upload,
read the currently served immutable paths and both channel pointers before
retrying. Match any uploaded assets to the candidate, retain any already
advanced key set, and resume with the exact candidate or a reviewed forward
correction. The last fully confirmed receipt records the prior baseline.
The receiving origin supplies evidence of any incomplete promotion.

Qualification covers roll-forward, missing assets, key rotation and
recovery before stable activation.
