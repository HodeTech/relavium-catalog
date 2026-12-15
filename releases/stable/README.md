# Stable setup releases

The first public [manifest](https://catalog.relavium.ai/v1/stable/manifest.json)
went live on 2026-12-15 at **epoch 1, sequence 3**. The development CLI
uses three independently embedded public roots. Two authorized the
[publisher](https://catalog.relavium.ai/v1/stable/keys/latest.json).
The maintainer approved single-operator custody for manual setup metadata.
No private key or signing credential belongs in this tree.

Use **sequence 3** for offline setup. Sequences 1 and 2 are archived
interoperability fixtures with earlier evidence. A fresh home can accept
their signatures until they expire. A client that has already seen sequence
3 rejects both earlier exchanges. All three contain the same provider
definitions and no prices.

| Sequence | Disposition | Public records |
| --- | --- | --- |
| 1 | Local signed candidate for client interoperability | [Receipt](1-1/release.json) |
| 2 | Local signed candidate adding numerical limit evidence | [Receipt](1-2/release.json) |
| 3 | First live generation, including the EVREN public inventory | [Receipt](1-3/release.json), [exchange](1-3/offline.json) |

The public selection covers 20 providers and 136 deployments. Each of
the 136 has evidence in the signed bundle. The 353 entries include
four verified tool round trips. No price rows were signed. The 38
remaining draft deployments were excluded. The [browser](https://catalog.relavium.ai/catalog/)
is a separate public projection. The [source records](../../curation/)
and [comparison pins](../../test/fixtures/catalog-comparison-v1/pins.json)
identify the reviewed inputs.

The 1/3 manifest payload SHA-256 is
`b1c26cfdbccdbbc6c9da0a58c418bbfce2e1241ececc54d39bc357a0a7616f6f`.
The receipt records the separate wire envelope digests, sizes, content
types and order. All five assets passed two public HTTPS readbacks.
The compiled Relavium development client installed the release twice,
verified it offline, exported it, imported it into another empty home
and rejected an older sequence. Clients without the embedded stable
profile need a client upgrade. A mirror cannot introduce new roots.

## Renewal windows

| Item | Expires in UTC | Action before expiry |
| --- | --- | --- |
| Manifest | 2027-01-14 17:36 | Publish a reviewed successor at sequence 4 or higher. |
| Publisher | 2027-03-15 17:36 | Authorize the next publisher and verify the transition with both clients. |
| Key set 1 | 2027-06-13 17:36 | Publish the linked successor signed by two distinct roots. |

Use the [publisher commands](../../docs/reference/publisher-cli.md#prepare-a-manual-setup-update)
and [operating procedure](../../docs/runbooks/promote-and-recover-a-catalog.md).
Retain the confirmed candidate and use it as the comparison baseline.
The historical tests verify archived exchanges at a fixed time. Live
verification always uses the actual clock. Publication requires a deliberate
operator action. Browser deployment cannot change the signed files.
