# Contribute catalog data

Use this runbook to propose a provider definition, model update, lifecycle
change, dated rate or source observation. The tracked
[example catalog](../../test/fixtures/example-catalog) is a synthetic source
tree. Real entries follow the shared
[source and validation contract](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/signed-model-catalog.md#publisher-source-and-validation)
once the versioned schema and qualified sources are available.
Use the [provider intake queue](provider-intake-queue.md) to review a new
candidate and the [curation tree](../../curation/README.md) for sourced drafts.

## Source layout

The source root contains these three directories, including any that are empty.

| Path | Contents | Filename convention |
| --- | --- | --- |
| `providers/<provider>.toml` | One public provider definition. | Provider IDs use 2–32 lowercase ASCII letters, digits and hyphens, starting with a letter or digit. |
| `models/<provider>/<file-id>.toml` | A model record with its exact public model ID and associated catalog facts. | The provider directory matches a file in `providers/`. The model filename uses a stable file ID. |
| `evidence/<id>.json` | A redacted, attributable source observation. | Evidence filenames follow the file ID rules. |

File IDs use 1–127 lowercase ASCII letters, digits, underscores, periods and
hyphens, starting with a letter or digit. Trailing periods and reserved stems
such as `con`, `nul`, `com1` and `lpt1` are rejected. Use regular files and
directories. An unrelated file inside a checked directory can fail inventory.
Store opaque upstream identifiers exactly inside records, including case or
slashes. For example, the fixture model filename is `chat-v1.toml` and its
stored model ID is `example/chat-v1`.

Keep candidates without an initial model in the [provider intake
queue](provider-intake-queue.md). The layout check requires at least one model
record for every provider in the source tree.

The fixture shows one [provider definition](../../test/fixtures/example-catalog/providers/example-ai.toml),
one [model record](../../test/fixtures/example-catalog/models/example-ai/chat-v1.toml)
and one [evidence record](../../test/fixtures/example-catalog/evidence/example-model-v1.json).
Use the exported shared schema for the complete set of production fields.

## Gather reviewable evidence

Use the [price observation format](../../curation/pricing-observations.md)
to record verified tariff facts in model TOML and link their evidence.

1. Identify the exact provider, model, route or deployment, and the public fact
   that changed. For a rate, include its billing unit, affected meter, effective
   time and relevant conditions.
2. Confirm the source has an accountable owner, an allowed collection method,
   redistribution approval and any required attribution. Use the applicable
   first-party or approved manual source for that fact.
3. Preserve the observation date, effective date, source and method as the
   shared contract requires. A correction adds evidence and retains the history
   of the previous fact. Give retirement and removals a documented lifecycle.
4. Keep credential-bearing material, private agreement details, account
   identifiers and private operator configuration in their authorized systems.
   Record only an approved public observation or safe review reference.
5. Explain the affected clients and the expected change. Include a redacted
   conformance result when a route, protocol or capability changes.

## Record reasoning controls

Set `[capabilities].reasoning = true` and describe the official API's accepted
controls in `[reasoning]`. Record exact wire values in `effortValues` and add
`toggle = true` only when the serving API supports an independent disable
switch for that model. A minimum level can still perform reasoning. A
reasoning-token rate describes billing and supplies no evidence for a control.

Set `reasoning_evidence_ref` at the top level to a source for that model or a
provider document that explicitly covers the model on its selected route.
Confirm that the source describes the protocol in the model record. A hosted
copy needs evidence from its serving platform. It can accept a different set
of options. If the source cannot establish the controls for that route, omit
the control declaration until it can be reviewed.

Normalization emits the controls in the deployment's signed model record
and associates the cited source with that deployment. The review report lists
the reasoning evidence references. If a provider uses a query to select the
API version of a documentation page, record the query-free page in
`sourceUrl` and the exact variant in `reviewUrl`. Both must point to the same
document. Only the query-free URL is included in signed evidence. Relavium
gates wire values on the exact
adapter and also applies the installation and route-qualification checks.

## Audit a serving platform

Check the platform's own inventory against its protocol, endpoint and
region documentation. Confirm the callable API ID for the specific route.
Model cards can list several IDs for one model, such as an in-Region ID
and regional or global inference profiles. Check lifecycle and account
eligibility separately from a public listing. Stage each model with
evidence for the API and deployment it will use.

Use named routes when an endpoint, API path or authentication mode changes.
Keep project- or resource-specific deployments in operator-bound
configuration. Document a platform capability that needs a new protocol
for subsequent qualification. The [Bedrock coverage audit](../../curation/model-coverage.md#amazon-bedrock)
shows how these checks apply to a multi-model platform.

## Review the change

| Change | Include in review |
| --- | --- |
| New provider, model, capability or limit | First-party or otherwise qualified evidence for the deployment, affected fields and the conformance result. |
| Price increase | Evidence, unit and meter, effective time, range check and comparison against the previous schedule. |
| Price decrease, tier, multiplier, removal or billing-class change | Human review of the effective-price diff, corroborated evidence and retained rate or lifecycle history. |
| Endpoint, auth, protocol, publish code or repository policy | Protected review, named affected routes or settings, qualification evidence and any operator relinking implications. |
| Source or attribution change | Permission and license evidence, public attribution wording and a path to request correction or removal. |

For a submission, identify which records changed, cite the supporting evidence
IDs, summarize the impact and record the checks you ran. Keep source claims,
adapter conformance and account availability distinct when describing the
result.

## Validate what is available

```bash
pnpm --silent catalog:check-layout test/fixtures/example-catalog
pnpm typecheck
pnpm test
```

Use your source root in place of the fixture path when validating a proposed
tree. The output is a stable inventory and establishes file layout. Check
semantic validity through the Relavium schema artifact as soon as it becomes
available to the publisher.

Real publication depends on end-to-end schema checks for reference integrity,
duplicates, lifecycle gaps, deletion intent, unsupported routes or profiles,
rate units, missing meters, overlapping intervals and qualified evidence. The
data build and review must also preserve prior observations and produce a
complete effective-price diff. The signed wire checks exercise integrity of
the result once those upstream steps produce a candidate. See the
[integration prerequisites](../README.md#integration-prerequisites).
