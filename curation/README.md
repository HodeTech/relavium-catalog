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

Record only sourced facts for the exact serving provider, route and model ID.
Omit an optional table or field when a source leaves it open. A missing
claim never means that the model rejects the feature. The audit reader
retains the historical `unverified` category for gap counts and existing
snapshots. The browser publishes only the supported claims and explicit
restrictions. Run the comparison to inspect each deployment's `missingFacts`.

Use `context_label` and `output_label` for rounded provider limits such as
`128K`. Link the original evidence just as for a numeric limit. Only exact
`context_tokens` and `max_output_tokens` enter the runtime contract.
For different output caps with thinking on and off, put both integers
in `limits.output_by_thinking` under `enabled` and `disabled`. If the API
only documents that input and output share an exact window, record
`output_bound = "remaining_context"`. Both forms require output evidence.
A shared bound leaves the exact maximum open. Neither form supplies a
fixed V1 maximum. For a deprecated deployment with a calendar date only,
use top-level `retirement_date` in YYYY-MM-DD form. The browser displays
that date without inventing an instant for `retires_at`.

| Table | Fact to record | Evidence |
|---|---|---|
| `[capabilities]` | Include available boolean flags such as `tools`, `vision`, `structured_output`, `reasoning` and `prompt_cache`. Record `tools_status` alongside each tool claim. | Separate the tools status from the capability table's general source status. A tool-specific documentation reference may be recorded as `tools_source_ref`. |
| `[reasoning]` | Record distinct native API `effortValues`, an evidenced `toggle`, or a documented `budgetTokens` range. Record documented equivalent spellings in editorial `effortAliases`. The signed control lists distinct levels. Use `no_effort_control` when published reasoning runs without an effort knob and `unsupported` when the provider rules out reasoning. | `reasoning_evidence_ref` points to the source for every stated control or confirmed absence. A generic compatible-API label gives no evidence about specific values. |
| `[cache]` | Use `automatic`, `explicit`, `automatic_and_explicit` or `unsupported`. A model-specific provider inventory may report automatic caching with `status = "advertised"` when every endpoint confirms it. | Source the cache behavior directly. Optional keys that only improve routing for automatically cached prefixes do not establish explicit cache retention. Read and write tariffs, applicable retention and their effective dates are recorded under price observations. |

Use `[capabilities.feature_sources]` to cite a separate source for
`streaming`, `structured_output`, `parallel_tools`, `vision`, `audio_input`
or `video_input`. The corresponding boolean must be present. Each reference
must match the model or provider, the API route and the evidence standard
of the capability record. A withheld feature citation removes the public
claim. Streaming and tool round trips have independent qualification rules.

Record `mandatory`, `defaultEnabled` and `defaultEffort` independently when
the serving API supplies them. An effort default must match a listed level.
Use `effortRange` for numeric effort and `budgetTokens` for a token count.
`defaultBudgetTokens` must fit the published range. `supportsTokenBudget`
can indicate support when no bounds are given. `persistent` is a separate
mode. For a conditional toggle, list the levels in `toggleEffortValues`.
V1 can carry only unconditional toggles, so the browser retains the
restriction and the candidate omits that toggle.
Set `effortBudgetExclusive = true` when the provider accepts either an
effort level or a token budget in a single request. Both are shown in
the browser. The V1 candidate offers the named levels alone.

An exact API inventory can establish `no_reasoning_parameter` for the route.
Leave the underlying reasoning capability unset in that case. A model with
`no_effort_control` may still have a token budget. Keep a provider's
reasoning announcement separate from the controls the API accepts.

Under `[cache]`, record `minPromptTokens`, `explicitTtlSeconds` and
`defaultExplicitTtlSeconds` where documented. For automatic prefix writes
with selectable retention, use `automaticTtlSeconds` and
`defaultAutomaticTtlSeconds` with `mode = "automatic"`. Selecting a duration
does not imply support for explicit cache breakpoints.
Set `automaticRequiresOptIn` when the service needs an activation field
before it places automatic breakpoints. A false upstream flag cannot override a documented gateway
mode. A cache rate alone cannot establish any mode.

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
explicitly says the route lacks tools. Omit both tool fields when the
provider has no applicable statement. A timeout, limited account, or overloaded provider
leaves the source status intact. Editorial statuses stay outside the
signed wire schema. The normalizer derives the runtime proof reference
from the approved round trip.

Inventory the source proposals with
`pnpm --silent catalog:check-layout curation`. This checks their on-disk
layout. The normalizer's `--report` includes every provider/route/model
deployment, its limits and metadata, separate streaming qualification and
price-candidate status. Authenticated discovery, dispatch and credit admission follow the
[MVP-9 release gates](https://github.com/HodeTech/Relavium/blob/development/docs/roadmap/phases/mvp-9.md#decisions-and-release-gates).
