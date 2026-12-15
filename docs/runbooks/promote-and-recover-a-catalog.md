# Promote and recover a catalog

Use this procedure for the static publication sequence, origin readback and
incident recovery. The [local rehearsal](../tutorials/rehearse-a-catalog-release.md)
uses synthetic data. The production actions below depend on authorized custody,
hosting and a protected release pipeline. The main Relavium
[operating runbook](https://github.com/HodeTech/Relavium/blob/development/docs/runbooks/operate-the-model-catalog.md)
owns the product qualification requirements.

## Manual stable setup

The maintainer approved the restricted single-operator mode for the
[first stable release](../../releases/stable/README.md). Use the
[manual setup projection](../reference/publisher-cli.md#prepare-a-manual-setup-update).
Only an approved publisher signs a routine successor using the current
root-authorized key set. The signing input is DSSE pre-authentication
encoding of the exact manifest bytes with the v1 manifest type. Keep the
key set envelope and signed payload bytes intact. Include the next
sequence, dates, compatible client floor, exact transfer descriptor,
and all retained withdrawals. Check that the publisher remains valid
throughout the intended publication window. Use the next key set and
two distinct root signatures when rotating publishers. Never place
private keys or signing credentials on the origin.

Rebuild the trusted comparison baseline in an empty directory from the
saved candidate or verified exchange and its matching contract. Use
`prepare` and `check-publication` with `--against` that baseline.
Serve only the five types of wire artifacts described below. Keep receipts,
operator notes and offline exchanges out of the HTTP tree. If a renewal
is missed, issue a fresh higher sequence. Never extend the old manifest
by editing it or by turning back the verification clock.

## Establish custody and inputs

- Identify the publisher owner, backup, root custodians and those authorized
  to sign, deploy or change origin policy. Establish separate staging and
  stable roots and signing environments.
- Use the approved signed exchange, independently trusted channel roots,
  minimum supported client matrix and matching versioned schema results.
  Record source qualification and attribution approval.
- Retain the last confirmed candidate, its exact immutable files and its
  receipt under operator control. Keep any in-progress promotion visible to
  the next operator. Use a protected writer or equivalent serialization for
  updates to a channel.
- Qualify the receiving HTTPS origin for exact bytes, redirects, caching,
  restoration, external readback and its operational policies. Define how to
  contact the owners during a failed promotion.

## Prepare and check

1. Confirm the exact intended channel and candidate identity. For an existing
   channel, identify the last confirmed candidate and reconcile it with any
   later state already visible at the origin.
2. Run `prepare` and then `check-publication` using the same inputs. Supply
   `--against` with the last confirmed candidate for an existing channel.
   Use the [publisher CLI reference](../reference/publisher-cli.md#command-forms)
   for syntax.
3. Confirm the sign-off for the exact candidate. Keep the offline exchange,
   release receipt, and all immutable files referenced by the current and
   previous generations.
4. Check the origin for any reused immutable path. Treat byte equality as an
   idempotent result. A different digest or length at the same path stops
   promotion. Reconcile the served object and trust state with the owner.

### Assemble the first source review

Use the [initial model shortlist](../../curation/initial-catalog.md#provider-and-model-scope)
to identify the exact providers, model IDs and route templates in the proposed
seed. The [price coverage](../../curation/pricing-observations.md#coverage-on-2026-12-06)
tracks the wider draft set. For each included source, record its responsible reviewer, collection
method, redistribution decision and required attribution. Keep account-specific
tariff evidence in the operator's approved custody. Record failed or withheld
routes with the evidence that would make them eligible.

For the eight open model tariffs, verify the exact published offering before
admission. Alibaba's Singapore Token Plan requires model-specific credit
deductions and a settled unit. Fireworks needs confirmation of the shared
serverless route for `gpt-oss-120b`. NVIDIA's prototype and deprecated endpoint
claims require their own availability and billing evidence. EVREN also needs
account-scoped credit and settlement evidence before activation.
[Open tariff evidence](../../curation/pricing-observations.md#unresolved-tariff-evidence)
· [EVREN qualification](../../curation/evren-qualification.md#credit-and-access-qualification)

The [public catalog issue tracker](https://github.com/HodeTech/relavium-catalog/issues)
can collect public factual corrections. Include the provider, exact model ID,
route, affected fields, source and effective date. The maintainer must record
the production correction owner and approved private incident channel before
activation, along with the data license and source decisions.

## Promote in order

Use the [verified receipt](../reference/prepared-publication.md#ordered-delivery)
as the upload list. For each asset, its receipt path gives the public location.
Use the approved deployment tooling for the host.

1. Upload missing immutable files. Read them back from the receiving origin
   and check their byte counts and hashes against the receipt. Ensure the
   previous generation's referenced files remain available.
2. Advance the keys pointer after validating the immutable files. Read the
   pointer back and confirm it matches the intended versioned key-set
   envelope. Confirm its channel and root-authorized lineage.
3. Advance the manifest pointer only after checking the keys pointer. Read
   it back and authenticate the manifest and the files it references. Use an
   external reader to check origin behavior beyond the upload process.
4. Verify current and older supported client behavior, first-run access and
   offline import. Check publication from two distinct regions or networks
   as required by the operating trial.
5. Record the candidate as confirmed only after readback and client checks.
   Keep the prior receipt and immutable assets according to the qualified
   retention policy.

Validate the bytes actually served, including gzip transfer objects. Check
for redirects, unexpected content encodings and stale pointer caches. Cache
behavior follows the [distribution contract](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/signed-model-catalog.md#distribution-contract).

## Resume a partial promotion

Pause pointer writes while identifying what external readers currently see.
Use the receiving origin and independent readback as evidence. The last
fully confirmed receipt still records the prior baseline.

| Observed state | Recovery action |
| --- | --- |
| Some immutable objects are present and both pointers still name the old state | Compare the present files with the exact candidate. Upload matching missing files, then continue the normal order. |
| The keys pointer advanced and the manifest pointer still serves the prior generation | Verify the advanced key set and retain it. Finish the exact candidate after checking all references, or use a reviewed forward correction consistent with the new key state. |
| Both pointers advanced while an asset is unavailable at some readers | Restore the exact immutable bytes at the expected path. Check origin and cache propagation independently, then repeat client verification before marking the generation confirmed. |
| An occupied immutable path has different bytes, or the observed trust head is unfamiliar | Suspend the promotion and preserve the conflicting bytes and observations. Have the authorized owners reconcile the state and choose a forward recovery under the signed contract. |

## Respond to a catalog incident

| Incident | First response | Recovery evidence |
| --- | --- | --- |
| Incorrect rates, capabilities or lifecycle facts | Identify the affected deployment and effective interval. Approve and sign a newer corrective generation. | The correction diff, verified new generation and intact historical basis for past runs. |
| Compromised publisher key or unauthorized route metadata | Suspend publication, alert the root custodians and use the authorized revocation and epoch recovery flow. | A current client and an older supported client recognize the new trust state. Fresh execution respects revocation. |
| Loss of the root threshold | Escalate to the trusted Relavium release process and record which clients can recover. | Updated client trust pins and verified recovery from the older boundary. |
| Stale mirror, outage or restricted network | Locate the affected origin or mirror. Restore exact immutable objects where authorized and provide an independently verified exchange through the approved operator channel. | Client readback and offline import demonstrate a usable authorized view, or enforcement of the client's stale or revoked state. |

Capture the channel, generation, wire and asset digests, affected paths, UTC
timestamps, client versions, region or network, outcome, owner and next action.
Keep privileged evidence in its approved custody system.

## Qualify stable operation

Measure drift accuracy, source availability, maintenance effort, publication
latency and regional visibility over the required four-week trial. Rehearse
publisher rotation, key expiry, corrective publication, a missing immutable
asset, a partial promotion, full outage and offline import. Record who restores
the origin and how the next operator resumes from observed state. Use reviewed
manual publication when automatic promotion remains unqualified.

Stable activation requires the evidence in the
[operational acceptance contract](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/signed-model-catalog.md#operational-acceptance)
and the [MVP-9 acceptance plan](https://github.com/HodeTech/Relavium/blob/development/docs/roadmap/phases/mvp-9.md#acceptance-and-evidence).
