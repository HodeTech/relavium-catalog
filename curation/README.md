# Catalog curation

This tree holds provider proposals and dated observations for review. A
proposal becomes eligible for publication after semantic validation with the
Relavium schema artifact, source review and the qualification for its actual
route. Keep these inputs outside signed releases until they pass those gates.

- [Initial catalog shortlist](initial-catalog.md) selects five providers and
  records their first model drafts and source evidence.
- [Provider intake queue](../docs/runbooks/provider-intake-queue.md) tracks the
  initial set of candidates and points to each provider's official material.
- [EVREN qualification notes](evren-qualification.md) record the evidence and
  remaining questions for the EVREN source draft.

The [provider records](providers) and [evidence records](evidence) also
hold ten documented chat-route drafts for subsequent review. These capture public base URLs and
API key formats. The authority to discover models or dispatch a request
requires route qualification, and rate admission requires separate dated
evidence. The observation time in a route evidence record identifies when
its interface was reviewed. For example, the Together AI draft points to
standard serverless inference, and region-specific endpoints need separate
route and billing checks.

Inventory the source proposals with
`pnpm --silent catalog:check-layout curation`. This checks their on-disk
layout. Authenticated discovery, dispatch and credit admission follow the
[MVP-9 release gates](https://github.com/HodeTech/Relavium/blob/development/docs/roadmap/phases/mvp-9.md#decisions-and-release-gates).
