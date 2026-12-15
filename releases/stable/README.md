# Stable setup releases

The first public [manifest](https://catalog.relavium.ai/v1/stable/manifest.json)
went live on 2026-12-15 at **epoch 1, sequence 3**. The development CLI
uses three independently embedded public roots. Two authorized the
[publisher](https://catalog.relavium.ai/v1/stable/keys/latest.json).
The maintainer approved single-operator custody for manual setup metadata.
No private key or signing credential belongs in this tree.

Use **sequence 4** for offline setup. Rebuild Relavium from
[the reviewed client](https://github.com/HodeTech/Relavium/commit/7ce5f5c2dfc2b6ac290d878462c24c8c240add53)
or a compatible successor before updating. Earlier development builds with
the same version string can lose access to the previous four OpenRouter
deployments after installing 1/4. For an existing OpenRouter connection,
review **Update from catalog** in Home to add the two new models.
An installation that has seen sequence 4 rejects earlier exchanges.

| Sequence | Disposition | Public records |
| --- | --- | --- |
| 1 | Local signed candidate for client interoperability | [Receipt](1-1/release.json) |
| 2 | Local signed candidate adding numerical limit evidence | [Receipt](1-2/release.json) |
| 3 | First live generation, including the EVREN public inventory | [Receipt](1-3/release.json), [exchange](1-3/offline.json) |
| 4 | Adds OpenRouter Juice 1 and Qwen3.8 Flash Next | [Receipt](1-4/release.json), [exchange](1-4/offline.json) |

The [1/3 comparison](../../test/fixtures/catalog-comparison-v1/1-3/pins.json)
records the 136 previous deployments and the proposed changes.
The current [pins](../../test/fixtures/catalog-comparison-v1/pins.json)
cover the same 20 providers with 138 deployments. All 353 previous
evidence records are intact. Two new records bring the total to 355,
including four verified tool round trips. All deployments have evidence.
The [browser](https://catalog.relavium.ai/catalog/) has informational
prices. The signed selection contains zero price rows and excludes the
remaining 38 draft deployments.

The 1/4 manifest payload SHA-256 is
`f1b996f3379c125d90ee71d90777d305475aec1bbf7e53e099b1579de0c26c9b`.
The [receipt](1-4/release.json) records the wire hashes, sizes, content
types and order. The reviewed CLI installed 1/3 and then 1/4 offline,
refused the earlier exchange and retained 1/4. All 138 route-specific
model explanations matched the bundled client.

## Renewal windows

| Item | Expires in UTC | Action before expiry |
| --- | --- | --- |
| Manifest | 2027-01-14 23:36 | Publish a reviewed successor at sequence 5 or higher. |
| Publisher | 2027-03-15 17:36 | Authorize the next publisher and verify the transition with both clients. |
| Key set 1 | 2027-06-13 17:36 | Publish the linked successor signed by two distinct roots. |

Use the [publisher commands](../../docs/reference/publisher-cli.md#prepare-a-manual-setup-update)
and [operating procedure](../../docs/runbooks/promote-and-recover-a-catalog.md).
Retain the confirmed candidate and use it as the comparison baseline.
The historical tests verify archived exchanges at a fixed time. Live
verification always uses the actual clock. Publication requires a deliberate
operator action. Browser deployment cannot change the signed files.
