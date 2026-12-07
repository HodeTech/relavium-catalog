# Prepared publication format

A prepared candidate is local input for a protected upload. It contains only
artifacts derived from a [verified offline exchange](publisher-cli.md#input-files)
and a receipt. `prepare` creates a unique candidate directory and writes
`release.json` last. Treat a candidate as ready for review after
`check-publication` succeeds with the same signed exchange, pins, client
version and prior baseline.

## Candidate tree

```text
release-<channel>-<epoch>-<sequence>-<unique>/
  release.json
  immutable/
    v1/objects/<bundle-sha256>.json[.gz]
    v1/<channel>/keys/<key-set-version>.json
    v1/snapshots/<channel>/<epoch>/<sequence>/manifest.json
  keys-pointer/
    v1/<channel>/keys/latest.json
  manifest-pointer/
    v1/<channel>/manifest.json
```

The immutable group contains every verified key-set version from the exchange.
The keys pointer has the exact same bytes as the latest versioned key-set
envelope in the candidate. The manifest pointer has the exact same bytes as the
versioned snapshot manifest. The bundle object retains the signed transfer
bytes. Envelope JSON can be serialized for transport while its authenticated
payload bytes remain identical.

## Release receipt

| Field | Meaning |
| --- | --- |
| `schemaVersion` | The local receipt format version, currently `1`. |
| `contractSha256` | Manifest digest of the Relavium runtime contract used to validate the candidate. Fixed-clock wire fixtures may omit it. |
| `generation` | Verified [generation identity](#generation-identity) for the candidate. |
| `steps` | Ordered groups, each with `directory`, `cachePolicy` and `assets`. |
| `assets[].path` | Origin-relative path beginning with `v1/`. Read the local file at `<candidate>/<directory>/<path>`. |
| `assets[].bytes` and `assets[].sha256` | Length and lowercase SHA-256 of the whole file to serve. |
| `assets[].contentType` | `application/json` for JSON and `application/gzip` for a gzip transfer object. |

Use the files named in the verified receipt. Its filenames and digest values
are derived from the signed exchange. `release.json` is an unsigned local
record. Keep it and the exact files in operator-controlled custody. Keep the
phase directory names and receipt outside the origin's public path space.

### Generation identity

| Field | Meaning |
| --- | --- |
| `channel`, `epoch`, `sequence` | The signed catalog coordinate. The channel is `staging` or `stable`. |
| `manifestSha256` | SHA-256 of the decoded signed manifest payload bytes. |
| `keySetVersion`, `keySetSha256` | Version and SHA-256 of the decoded payload of the highest verified key set in the supplied chain. The manifest may name an earlier authorized version in that chain. |

The generation digests identify authenticated payloads. The receipt's asset
digests identify complete served files, including any DSSE wrapper. Use asset
digests for transport readback and generation digests for trust lineage.

## Ordered delivery

| Order | Directory | Cache policy | Before moving on |
| --- | --- | --- | --- |
| 1 | `immutable` | `immutable` | Confirm every bundle, versioned key set and snapshot is served at its `v1/` path with identical bytes. An occupied immutable path must already match. |
| 2 | `keys-pointer` | `revalidate` | Confirm `keys/latest.json` resolves to the intended key-set bytes and that the corresponding versioned keys are already available. |
| 3 | `manifest-pointer` | `revalidate` | Confirm the advertised manifest and all referenced immutable files can be fetched and verified together. |

The receipt names cache behavior. Map it to the qualified origin or delivery
pipeline. Serve a `.json.gz` file as the exact gzip asset using identity HTTP
content encoding. Reject origin redirects under the catalog contract and retain
immutable files referenced by current and previous generations during
propagation. See the [promotion runbook](../runbooks/promote-and-recover-a-catalog.md#promote-in-order).

## Baseline handling

For an existing channel, retain the exact candidate used in the last confirmed
publication and pass its directory as `--against`. Candidate preparation and
checking use that directory's receipt as trusted operator input. They apply
channel, epoch, key lineage and sequence rules relative to its generation.
They also compare previous key-set envelopes and any reused snapshot coordinate
byte for byte. Carry forward the original envelopes when assembling a rotation.

Without `--against`, preparation and checking use the signed bootstrap floor
and sequence jump bound. The baseline check covers the supplied local history.
After an interrupted promotion, reconcile that history with actual origin
state before any write to a pointer or immutable path. An older receipt cannot
represent a pointer already advanced at the origin. Use the [recovery
procedure](../runbooks/promote-and-recover-a-catalog.md#resume-a-partial-promotion).
