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
- [MVP-9 qualification checkpoint](qualification-2026-12-07.md) and its
  [deployment inventory](qualification-2026-12-07.json) distinguish source,
  account, conformance and price evidence for every curated deployment.
- [Tool calling audit](tool-calling-audit-2026-12-08.md) records source and
  live coverage for the current catalog, including transient provider results.

The [provider records](providers), [model records](models) and
[evidence records](evidence) capture public base URLs, authentication modes and
exact model IDs. Discovery and dispatch require route qualification. Price
admission requires separate dated evidence. The observation time in an evidence
record identifies when its public source was reviewed.

Every model TOML records three related facts for its exact serving provider,
route and model ID.

| Table | Fact to record | Evidence |
|---|---|---|
| `[capabilities]` | Include available boolean flags such as `tools`, `vision`, `structured_output`, `reasoning` and `prompt_cache`. Record `tools_status` for every curated route. | Separate the tools status from the capability table's general source status. A tool-specific documentation reference may be recorded as `tools_source_ref`. |
| `[reasoning]` | Record distinct native API `effortValues`, an evidenced `toggle`, or a documented `budgetTokens` range. Record documented equivalent spellings in editorial `effortAliases`. The signed control lists distinct levels. Use `no_effort_control` when published reasoning runs without an effort knob, `unsupported` when the provider rules out reasoning, and `unverified` while evidence is missing. | `reasoning_evidence_ref` points to the source for every stated control or confirmed absence. A generic compatible-API label gives no evidence about specific values. |
| `[cache]` | Use `automatic`, `explicit`, `automatic_and_explicit`, `unsupported` or `unverified`. | Source the cache behavior directly. Optional keys that only improve routing for automatically cached prefixes do not establish explicit cache retention. Read and write tariffs, applicable retention and their effective dates are recorded under price observations. |

Normalization includes documented capabilities and controls in the staged
wire schema. Positive `streaming` additionally requires a separate
`streaming_evidence_ref` with exact-model, single-route contract evidence and
a separate `streamingConformance` observation (bounded output, terminal,
usage and observed visible text). Earlier observations whose narrative did
not retain the visible-text fact remain marked `not_retained` and do not
confer positive runtime streaming eligibility. A
documented stream without that evidence remains a source claim. The audit
report preserves the other evidence and shows
coverage by status. Relavium applies the installed signed generation and
route's adapter support before offering an operational control. Each metadata evidence record has a
`metadataRoutes` array that names the serving API routes covered by the
source. The provider and model scope still apply. Exact documented
controls require API documentation or a contract. Inventory evidence
supports editorial observations. The array stays in source curation.

For `tools_status`, use `verified` with a reviewed `tools_evidence_ref` for
the exact current profile and a separately qualified text stream. Use
`documented` for exact serving API documentation and `advertised` for a
provider listing claim. Use `unsupported` when serving documentation
explicitly says the route lacks tools, and `unverified` while exact
evidence is missing. A timeout, limited account, or overloaded provider
leaves the source status intact. Editorial statuses stay outside the
signed wire schema. The normalizer derives the runtime proof reference
from the approved round trip.

Inventory the source proposals with
`pnpm --silent catalog:check-layout curation`. This checks their on-disk
layout. The normalizer's `--report` includes every provider/route/model
deployment, its limits and metadata, separate streaming qualification and
price-candidate status. Authenticated discovery, dispatch and credit admission follow the
[MVP-9 release gates](https://github.com/HodeTech/Relavium/blob/development/docs/roadmap/phases/mvp-9.md#decisions-and-release-gates).
