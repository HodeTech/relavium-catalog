# Catalog curation

This tree holds provider proposals with at least one model record and dated
observations for review. Providers awaiting a first model record are tracked
in the intake queue. A proposal becomes eligible for publication after
semantic validation with the Relavium schema artifact, source review and route
qualification. Keep these inputs outside signed releases until they pass
those gates.

- [Initial catalog shortlist](initial-catalog.md) selects five providers and
  records their first model drafts and source evidence.
- [Direct and hosted model coverage](model-coverage.md) maps the current
  expansion to its serving platforms and records account and route requirements.
- [Price observations](pricing-observations.md) covers dated tariffs, source
  evidence, billing scope and unresolved coverage.
- [Provider intake queue](../docs/runbooks/provider-intake-queue.md) tracks the
  initial set of candidates and points to each provider's official material.
- [EVREN qualification notes](evren-qualification.md) record the evidence and
  remaining questions for the EVREN source draft.

The [provider records](providers), [model records](models) and
[evidence records](evidence) capture public base URLs, authentication modes and
exact model IDs. Discovery and dispatch require route qualification. Price
admission requires separate dated evidence. The observation time in an evidence
record identifies when its public source was reviewed.

Inventory the source proposals with
`pnpm --silent catalog:check-layout curation`. This checks their on-disk
layout. Authenticated discovery, dispatch and credit admission follow the
[MVP-9 release gates](https://github.com/HodeTech/Relavium/blob/development/docs/roadmap/phases/mvp-9.md#decisions-and-release-gates).
