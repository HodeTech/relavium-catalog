# Publication flow

```mermaid
flowchart LR
    Sources["Provider, model and evidence records"]
    Layout["Source layout inventory"]
    Schema["Relavium versioned schema and fixtures"]
    Normalize["Normalize and validate records"]
    Fixture["Pre-normalized fixture or prepared input"]
    Build["Build deterministic bundle"]
    Sign["External protected signing"]
    Pins["Channel public roots supplied independently"]
    Exchange["Pack and verify offline exchange"]
    Prior["Last confirmed publication"]
    Candidate["Prepare and recheck local candidate"]
    Origin["Controlled static origin"]
    Client["Relavium verifies and installs"]

    Sources --> Layout
    Layout -.-> Normalize
    Schema -.-> Normalize
    Normalize -.-> Build
    Fixture --> Build
    Build --> Sign
    Build --> Exchange
    Sign --> Exchange
    Pins --> Exchange
    Exchange --> Candidate
    Prior --> Candidate
    Candidate -.-> Origin
    Origin -.-> Client
```

The solid paths show the supported local handoffs. Signing is external to the
publisher CLI. The dashed paths require the shared semantic schema or a
qualified deployment and integration workflow.

## Ownership and trust

The catalog repository owns public source records, publisher tooling and the
local candidate format. The main Relavium repository owns catalog schema
versions, the signed wire contract and runtime admission. The externally
qualified signer authorizes a manifest over an exact bundle descriptor, while
separate root custodians authorize and revoke publisher keys. The publisher
verifier receives trusted public roots through a separate input. [ADR-0187](https://github.com/HodeTech/Relavium/blob/development/docs/decisions/0187-model-catalog-is-independently-published-and-verified.md)

The publisher handles public data. Provider credentials, account-specific
availability, private endpoints, operator rates and approved execution bindings
belong to the client or the operator. Catalog metadata can describe a route.
The receiving client controls whether that route has execution authority.
[Provider and model resolution](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/provider-and-model-resolution.md)

## From bytes to a candidate

The [publisher CLI](../reference/publisher-cli.md) inventories source records
and builds transfer bytes from pre-normalized JSON. Packing authenticates the
key chain and manifest and checks those exact transfer bytes against the signed
descriptor. Preparing a candidate repeats verification before writing files and
derives served paths from verified metadata.

The [prepared publication format](../reference/prepared-publication.md) gives
immutable assets and mutable pointers separate locations. It records enough
information to recheck each asset and preserve previously served bytes. The
signatures authenticate the exact payload inside each envelope. The receipt
also records the SHA-256 of each complete file, which is the digest used for
origin readback.

## From a candidate to a client

The [publication runbook](../runbooks/promote-and-recover-a-catalog.md) orders
asset uploads and pointer updates so clients can resolve a complete generation.
Origin readback observes what prospective clients can actually fetch. A
protected release pipeline and installed-client checks must establish that
evidence before activation. The client owns trust persistence, atomic
installation, seed fallback and spending policy.
[Signed model catalog contract](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/signed-model-catalog.md)
