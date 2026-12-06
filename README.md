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
