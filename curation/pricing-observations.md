# Catalog price observations

The model TOML files retain dated public tariff observations for their exact
provider, model ID and route. The publisher currently verifies synthetic
signed fixtures. Runtime rates remain subject to the versioned Relavium
schema, route and meter qualification, source redistribution review and
protected promotion. [Signed catalog contract](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/signed-model-catalog.md#publisher-source-and-validation)

## Record a source observation

Append a `[[price_observations]]` table to the model's TOML. Keep earlier
observations. Reference a separate JSON evidence record under `evidence/`.
A provider-level tariff can support several model records if the source
identifies each model or explicitly applies to its route.

| Field | Meaning |
| --- | --- |
| `evidence_ref` | Evidence file ID. It identifies the public source and its retrieval time. |
| `route` and `scope` | Named catalog route and the source's product, payment plan, region, mode or applicable circumstances. |
| `unit` | Published billing unit, such as USD or a provider-scoped credit. |
| `starts_on`, `ends_on` | Optional calendar dates as published. The last date is inclusive. Use `notes` for a stated timezone or boundary condition. |
| `effective_from`, `effective_until` | Optional exact published UTC bounds. The upper bound is exclusive. An evidence record whose effective and retrieval timestamps match uses the retrieval time as the earliest applicability verified in this catalog unless the source establishes that exact start. |
| `min_input_tokens`, `max_input_tokens` | Optional inclusive input-token limits of a source-backed tier. Use the provider's definition of input, including cache reads and writes when counted. Check the scope for a full-request or session-wide charge. |
| `rates` | One or more rates with `meter`, decimal-string `amount`, positive integer `per`, `quantity_unit` and optional source-backed `condition`. |
| `notes` | Optional limitations needed to interpret a rate, including discounts, unavailable counters or higher-cost routes. |
| `observation_only` | Flags data reserved for inspection, such as a routed catalog quote or a currency outside the v1 billing contract. |

Observations can represent source-only meters and conditions such as cache
storage, character charges and promotional dates. The final price normalizer
must establish their compatibility with the [billing contract](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/provider-and-model-resolution.md#billing-record-and-arithmetic)
before admitting them to the signed `prices[]` payload. A missing meter stays
unknown. A stated zero applies only to the source's explicit billing scope.

## Check and review changes

Run the source audit with Python 3.11 or newer.

```bash
python3 -B scripts/catalog_prices.py curation
python3 -B scripts/catalog_prices.py curation --against /path/to/previous/curation
```

The audit checks exact provider and model IDs, unique named routes, evidence links,
UTC dates, rates, and conflicting intervals for a shared meter in the same
route, unit, scope and condition. It compares date-only bounds with date-only
bounds and exact UTC bounds with exact UTC bounds. A possible conflict between
the two date precisions requires comparable bounds before it can pass.
Conditions expressed in notes and observations marked inspection-only still
need human interpretation. Non-USD source observations currently require the
inspection-only flag.

With `--against`, the report includes before and after source records per
provider, model, route, scope and unit. It shows added and removed records,
effective bounds, changed amounts, and changes to inspection-only status.
Referenced evidence changes appear separately, even with identical amounts.
CI compares pull requests with their base commit and development pushes with
their prior commit. If an older tree fails today's audit, the report shows an
invalid baseline and the reason so a repair can still pass current-source
validation. Review that repair using the Git diff. The report supports price
review before the versioned publisher applies the runtime billing contract.

## Coverage on 2026-12-06

The review found 248 tariff observations across 137 of the 145 exact
provider/model pairs. Each row below counts models once, including models with
multiple processing modes, context bounds or dated promotions.

| Provider | Catalog models reviewed | Models with published observations | Models with unresolved tariffs |
| --- | ---: | ---: | ---: |
| Alibaba | 3 | 0 | 3 |
| Amazon Bedrock | 26 | 26 | 0 |
| Anthropic | 8 | 8 | 0 |
| DeepInfra | 10 | 10 | 0 |
| DeepSeek | 2 | 2 | 0 |
| EVREN | 5 | 5 | 0 |
| Fireworks AI | 4 | 3 | 1 |
| Gemini | 7 | 7 | 0 |
| Meta | 3 | 3 | 0 |
| MiniMax | 3 | 3 | 0 |
| Moonshot AI | 2 | 2 | 0 |
| NVIDIA | 4 | 0 | 4 |
| OpenAI | 12 | 12 | 0 |
| OpenRouter | 36 | 36 | 0 |
| SubQ | 1 | 1 | 0 |
| Tencent TokenHub | 2 | 2 | 0 |
| Together AI | 9 | 9 | 0 |
| xAI | 1 | 1 | 0 |
| Xiaomi | 3 | 3 | 0 |
| Z.AI | 4 | 4 | 0 |
| **Total** | **145** | **137** | **8** |

The 44 model-list observations across 36 OpenRouter models use
`observation_only = true`.
They can vary with upstream endpoint selection. An exact route tariff still
requires evidence for the upstream deployment. Tencent's Singapore
China-account route uses published CNY values. Xiaomi's account-region tariffs
keep their original currencies. CNY observations remain outside v1 billing
admission. EVREN prices stay in `evren:CR` and use `observation_only = true`
until its reported meters and settlement are qualified. The peak hours,
holiday exclusion and separately advertised reasoning rate are part of that
qualification. Bedrock scopes each price to the calling Region and the named
inference profile. Current observations use `us-west-2`. [OpenRouter pricing
overrides](https://openrouter.ai/docs/guides/overview/models#pricing-overrides) ·
[AWS cross-Region billing](https://docs.aws.amazon.com/bedrock/latest/userguide/cross-region-inference.html) ·
[EVREN qualification](evren-qualification.md)

The GPT-5.5 model card describes its long-context price at the session level.
Both tiers remain observations until session-level settlement is qualified.
DeepInfra's published promotional tariffs for DeepSeek V4.1 Flash, Kimi K3.1
Pro and Qwen3.8 27B also remain observations pending an end date and settlement
policy. [GPT-5.5 model card](https://developers.openai.com/api/docs/models/gpt-5.5)

### Unresolved tariff evidence

The first-release source review rechecked these offerings on 2026-12-06.
The eight tariffs remain outside the proposed seed priced set. A provider
can supply the missing evidence through the
[source review procedure](../docs/runbooks/promote-and-recover-a-catalog.md#assemble-the-first-source-review).

| Provider and models | Evidence needed to record rates |
| --- | --- |
| Alibaba Singapore Token Plan · `qwen3.8-flash`, `qwen3.8-max`, `qwen4-max` | The public plan documentation describes credits, quotas and usage factors. An exact model-and-meter credit schedule for this endpoint is still needed. [Token Plan usage quota](https://www.alibabacloud.com/help/en/model-studio/token-plan-usage-quota) |
| Fireworks AI · `accounts/fireworks/models/gpt-oss-120b` | The exact model page marks serverless unsupported while the public pricing table still includes this model. Confirm the shared serverless route with Fireworks before assigning a rate. [Model page](https://fireworks.ai/models/fireworks/gpt-oss-120b) · [Pricing](https://fireworks.ai/pricing) |
| NVIDIA hosted NIM · `nvidia/nemotron-3-ultra-550b-a55b`, `nvidia/nemotron-3.5-lightning-30b-a3b`, `nvidia/nemotron-3.5-super-vl-120b-a12b` | The exact model cards advertise free prototype access on the catalog endpoint. They provide no model-specific rates or settled billing terms for general use. [Ultra](https://build.nvidia.com/nvidia/nemotron-3-ultra-550b-a55b) · [Lightning](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b) · [Super VL](https://build.nvidia.com/nvidia/nemotron-3.5-super-vl-120b-a12b) |
| NVIDIA hosted NIM · `nvidia/nemotron-3-super-120b-a12b` | NVIDIA marks the hosted free endpoint deprecated. Partner and self-hosted offerings need their own route and price evidence. [Nemotron 3 Super](https://build.nvidia.com/nvidia/nemotron-3-super-120b-a12b) |
