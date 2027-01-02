# Catalog price observations

## January 1 refresh

The [browser candidate](model-coverage.md#inventory-refresh-2027-01-01)
includes 350 dated quotes for 187 of 194 routes. The other seven use four
Alibaba credit plans and three NVIDIA developer access offers. The full draft
has 501 observations on 233 routes, including 36 additions in this review.
It retains 92 superseded quotes for comparison. Signed billing is unchanged.
All amounts below are USD per million tokens.

### OpenRouter quotes

The [model list](https://openrouter.ai/api/v1/models) can show the current
time band. For DeepSeek V4.1 Flash 1214, the checker compares all three rates
together against each published band. Peak hours are weekdays from 01:00 to
04:00 and 06:00 to 10:00 UTC. Weekends use off-peak pricing.

| Model | Scope | Input | Output | Cache read |
|---|---|---:|---:|---:|
| [`deepseek/deepseek-v4-pro`](models/openrouter/deepseek-deepseek-v4-pro.toml) | Standard routing | 1.3 | 2.6 | 0.1 |
| [`deepseek/deepseek-v4.1-flash-1214`](models/openrouter/deepseek-deepseek-v4.1-flash-1214.toml) | Off peak including weekends | 0.15 | 0.6 | 0.003 |
| [`deepseek/deepseek-v4.1-flash-1214`](models/openrouter/deepseek-deepseek-v4.1-flash-1214.toml) | Weekdays 01–04 and 06–10 UTC | 0.3 | 1.2 | 0.006 |
| [`deepseek/deepseek-v4.1-flash`](models/openrouter/deepseek-deepseek-v4.1-flash.toml) | Standard routing | 0.13 | 0.59 | 0.002 |
| [`google/gemma-4-31b-it`](models/openrouter/google-gemma-4-31b-it.toml) | PrimeIntellect via OpenRouter | 0.029 | 0.049 | 0.015 |
| [`mistralai/mistral-5-flash`](models/openrouter/mistralai-mistral-5-flash.toml) | Standard routing | 0.168 | 0.48 | 0.02 |
| [`mistralai/mistral-5-nano`](models/openrouter/mistralai-mistral-5-nano.toml) | Standard routing | 0.084 | 0.24 | 0.01 |
| [`tencent/hy4.1-flash:tee`](models/openrouter/tencent-hy4.1-flash-tee.toml) | Standard routing | 0.6 | 2.4 | 0.06 |
| [`z-ai/glm-5.3`](models/openrouter/z-ai-glm-5.3.toml) | Standard routing | 0.0774 | 1.554 | 0.0765 |
| [`z-ai/glm-5.4:tee`](models/openrouter/z-ai-glm-5.4-tee.toml) | Standard routing | 1.4 | 4.4 | 0.25998 |

For Gemma 4 31B, the [individual offer](https://openrouter.ai/api/v1/model/google/gemma-4-31b-it)
still returns 0.041, 0.069 and 0.021. The list matches the
[active PrimeIntellect endpoint](https://openrouter.ai/api/v1/models/google/gemma-4-31b-it/endpoints)
at the lower amounts above. The new observation names that endpoint.
The draft check continues to flag this discrepancy. The browser excludes the model.

### Other providers

- [Bedrock Kimi K3.2 Flash](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-moonshot-ai-kimi-k3-2-flash.html)
  Standard input, output, cache read and 30-minute write cost 0.36, 1.44, 0.0072 and
  0.54 on Global and 0.396, 1.584, 0.00792 and 0.594 on US routing. Priority uses
  1.75 times Standard. Flex uses half the Standard rates.
- [Fireworks](https://docs.fireworks.ai/serverless/pricing) added a Kimi K3.1 Pro Flex
  rate and published tiers for the four added chat routes. For Kimi K3.2 Flash the
  Flex router charges 0.15 for input and 0.6 for output. Cached input is free through
  January 31, 2027 and costs 0.003 starting February 1. Spot and Standard keep
  separate quotes.
- [Together AI](https://docs.together.ai/docs/serverless/models.md) lists 0.075 for
  input, 0.30 for output and 0.0015 for cached input on DeepSeek V4.1 Flash 1214 Spot.
  The prior table listed 0.06 and 0.24 without a cache quote.
- [Grok 5 Beta](https://docs.grok.com/developers/grok-5-beta) publishes promotional
  and list rates. The 50% beta discount requires eligible access. At 256,000 prompt
  tokens the higher band applies to the full request. All four quotes are draft only.
- The Tencent HY4 discount expired at 16:00 UTC on December 31. The scheduled
  Gemini 3.6 and 3.8 rates were already recorded. The [SubQ price page](https://subq.ai/pricing)
  gives January 4, 2027 at 01:00 UTC as the end of its promotion.

## December 29 refresh

The [browser candidate](model-coverage.md#inventory-refresh-2026-12-29)
shows 327 price observations on 179 of 186 routes. Four Alibaba plans use
credits and three NVIDIA routes have developer terms. The full draft
includes 465 observations across 224 deployments. This review adds 26
observations. The archive retains 83 superseded observations. These changes
leave signed client billing unchanged.

### OpenRouter offers

The [model list](https://openrouter.ai/api/v1/models) and individual offers
agree on six revised quotes and eight new ones. Values are USD per million
tokens. Routing can change the actual invoice. Cache availability depends
on the endpoint that processes the request.

| Exact model ID | Input | Output | Cache read |
|---|---:|---:|---:|
| [deepseek/deepseek-v3.2:tee](models/openrouter/deepseek-deepseek-v3.2-tee.toml) | 1.42 | 4.7 | 0.2982 |
| [deepseek/deepseek-v4-pro](models/openrouter/deepseek-deepseek-v4-pro.toml) | 0.89 | 1.5069 | 0.2 |
| [deepseek/deepseek-v4.1-flash-1214](models/openrouter/deepseek-deepseek-v4.1-flash-1214.toml) | 0.015 | 0.06 | 0.0003 |
| [deepseek/deepseek-v4.1-flash](models/openrouter/deepseek-deepseek-v4.1-flash.toml) | 0.05 | 0.24 | 0.018 |
| [google/gemma-4-31b-it](models/openrouter/google-gemma-4-31b-it.toml) | 0.083 | 0.139 | 0.042 |
| [meta/muse-glimmer-1.5:tee](models/openrouter/meta-muse-glimmer-1.5-tee.toml) | 0.3 | 1.2 | 0.039 |
| [mistralai/mistral-nemo:tee](models/openrouter/mistralai-mistral-nemo-tee.toml) | 0.03 | 0.03 | 0.015 |
| [moonshotai/kimi-k3.1-pro:tee](models/openrouter/moonshotai-kimi-k3.1-pro-tee.toml) | 2.7 | 13.5 | 0.27 |
| [moonshotai/kimi-k3.2-flash](models/openrouter/moonshotai-kimi-k3.2-flash.toml) | 0.3 | 1.2 | 0.006 |
| [nvidia/nemotron-3.5-lightning](models/openrouter/nvidia-nemotron-3.5-lightning.toml) | 0.05 | 0.16 | 0.01 |
| [openai/gpt-oss-120b:tee](models/openrouter/openai-gpt-oss-120b-tee.toml) | 0.12 | 0.5 | 0.042 |
| [qwen/qwen3-30b-a3b-instruct-2507:tee](models/openrouter/qwen-qwen3-30b-a3b-instruct-2507-tee.toml) | 0.1 | 0.32 | 0.05 |
| [qwen/qwen3-coder-next:tee](models/openrouter/qwen-qwen3-coder-next-tee.toml) | 0.11 | 0.8 | 0.0495 |
| [qwen/qwen3-vl-30b-a3b-instruct:tee](models/openrouter/qwen-qwen3-vl-30b-a3b-instruct-tee.toml) | 0.17 | 0.65 | 0.085 |

The [MiniMax M3.1 Flash](models/openrouter/minimax-minimax-m3.1-flash.toml)
list and detail captures around 15:00 UTC returned different current prices.
Both responses have the same two UTC windows with identical rates. The
lower prices apply from 15:00 to 01:00 UTC. Both windows are retained.

### Provider tariffs

- [Direct Kimi K3.2 Flash](https://platform.kimi.ai/docs/pricing/chat) lists 0.30 input,
  1.20 output and 0.006 cached input per million tokens in USD. The write costs
  0.30 for the default five minutes or 0.60 for one hour. The [chat API](https://platform.kimi.ai/docs/api/chat.md)
  uses automatic writes. Explicit breakpoints fail with HTTP 400.
- [Fireworks GLM 5.4 Spot](https://docs.fireworks.ai/updates/changelog.md) lists
  0.70 input, 2.20 output and 0.13 cached input. Select the Spot service tier.
- DeepInfra [Qwen4 35B A3B](https://deepinfra.com/Qwen/Qwen4-35B-A3B)
  lists a 20% discount without an end date. The [API](https://api.deepinfra.com/models/Qwen/Qwen4-35B-A3B)
  gives the multiplier for cached input. The unrounded promotional rates are
  0.048 input, 0.288 output and 0.0024 cached input.
  [Ling 3.3](https://deepinfra.com/inclusionAI/Ling-3.3-flash) lists 0.30, 0.90
  and 0.06 respectively. [SOV Omni](https://deepinfra.com/salesforce-sovereign-intelligence/SOV-Omni-1-Mini)
  lists 0.20 input and 0.40 output. Audio counts as input. No cached rate is quoted.
- [EVREN Gemma 4 26B MoE](models/evren/gemma-4-26b-moe.toml) quotes 0.378 CR input,
  1.285 CR output, 0.045 CR cached input and 1.285 CR reasoning per million
  tokens. The peak multiplier is two on weekdays from 09:00 to 18:00 Istanbul time,
  excluding January 1. Confirm the usage breakdown before adding reasoning charges.
- The [SubQ pricing page](https://subq.ai/pricing) extends the 50% Savant offer
  through January 3 at 17:00 PST (January 4 at 01:00 UTC). The [model guide](https://docs.subq.ai/using-the-api/models/)
  still shows December 27. The pricing page confirms 0.05 input, 0.25 output
  and 0.005 cached input. Only the guide itemizes the discounted image rate
  of 0.10. Confirm that rate before sending images. Direct Savant 1.5 requires early access.

## December 25 refresh

The [browser candidate](model-coverage.md#inventory-refresh-2026-12-25)
shows all 317 current observations for its 171 priced routes. Four Alibaba
deployments use plan credits and three NVIDIA deployments offer developer
access. The full draft retains 439 observations on 212 routes, including
73 historical quotes. The 33 new observations are for review only.
Signed client billing remains unchanged.

### Routed prices

The [OpenRouter model feed](https://openrouter.ai/api/v1/models) and individual
model records agree on these rates. Prices are USD per million tokens.
A dash means the offer omitted the meter. A zero is an explicit quote.
The selected provider may change between requests.

| Exact model ID | Input | Output | Cache read |
|---|---:|---:|---:|
| [deepseek/deepseek-v4-pro](models/openrouter/deepseek-deepseek-v4-pro.toml) | 0.87894 | 1.5146 | 0.2 |
| [deepseek/deepseek-v4.1-flash-1214](models/openrouter/deepseek-deepseek-v4.1-flash-1214.toml) | 0.02 | 0.1 | 0.018 |
| [deepseek/deepseek-v4.1-flash-1214:tee](models/openrouter/deepseek-deepseek-v4.1-flash-1214-tee.toml) | 0.21 | 1.1 | 0.0021 |
| [juice/juice-1](models/openrouter/juice-juice-1.toml) | 4 | 22 | — |
| [moonshotai/kimi-k3.1-pro](models/openrouter/moonshotai-kimi-k3.1-pro.toml) | 0.3 | 8 | 0.15 |
| [moonshotai/kimi-k3:tee](models/openrouter/moonshotai-kimi-k3-tee.toml) | 2.3 | 12 | 0.17411 |
| [particle-ai/particle-1:free](models/openrouter/particle-ai-particle-1-free.toml) | 0 | 0 | — |
| [tencent/hy4.1-flash](models/openrouter/tencent-hy4.1-flash.toml) | 0.035 | 0.1405 | 0.0015 |
| [z-ai/glm-5.3](models/openrouter/z-ai-glm-5.3.toml) | 0.45 | 2 | 0 |
| [z-ai/glm-5.3-flash](models/openrouter/z-ai-glm-5.3-flash.toml) | 0.075 | 0.25 | 0.015 |

### DeepInfra

The following base prices are now listed without a discount. The figures
below apply the published multipliers before display rounding. Each cell
gives input, output and cache read in USD per million tokens.

| Model | Standard | Priority | Flex |
|---|---|---|---|
| [DeepSeek V4.1 Flash](models/deepinfra/deepseek-ai-deepseek-v4.1-flash.toml) | 0.14 / 0.42 / 0.0042 | 0.21 / 0.63 / 0.0063 | 0.112 / 0.336 / 0.00336 |
| [DeepSeek V4.1 Flash 1214](models/deepinfra/deepseek-ai-deepseek-v4.1-flash-1214.toml) | 0.098 / 0.294 / 0.00294 | — | — |
| [Qwen3.8 27B](models/deepinfra/qwen-qwen3.8-27b.toml) | 0.15 / 1.875 / 0.0375 | 0.225 / 2.8125 / 0.05625 | 0.12 / 1.50 / 0.03 |

[HY4.1 Flash](models/deepinfra/tencent-hy4.1-flash.toml) has a 20% discount
with no published end date. [Kimi K3.1 Pro](models/deepinfra/moonshotai-kimi-k3.1-pro.toml)
now has a 1x Flex multiplier during its 5% promotion.
[GLM-5.4](models/deepinfra/zai-org-glm-5.4.toml) lists 1.19 / 3.74 / 0.221.
The public inventory check validates tier counts and multipliers against
the current Standard price, including cache reads.

Five previously hidden list prices now have model-specific confirmations
for DeepSeek V4 Pro, Gemma 4 31B IT, MiniMax M3, Kimi K3.1 Pro and Nemotron
3 Super 120B. Each confirmation pins a single unchanged base quote. Each
other tier keeps its own citation. The comparison withdraws only the stale
DeepSeek V4.1 Flash and Qwen3.8 27B price candidates. The 29 remaining draft
candidates match the prior rates, including 27 in the browser selection.

### Fireworks AI

[Serverless pricing](https://docs.fireworks.ai/serverless/pricing.md)
covers Standard, Priority and eligible Spot offers. The [GLM-5.4 portal](https://app.fireworks.ai/models/fireworks/glm-5p4)
quotes its own Standard and Priority rates. The refresh adds Spot rates
for DeepSeek V4.1 Flash 1214 and Kimi K3.1 Pro. The new GLM-5.3 Flash
Ultra-fast preview uses a [separate router ID](https://docs.fireworks.ai/serverless/serverless-modes.md).
Its price and dedicated or adapter charges do not enter the base chat comparison.

The model TOML files retain dated public tariff observations for their exact
provider, model ID and route. The publisher verifies signed setup releases and
synthetic fixtures. Runtime rates remain subject to the versioned Relavium
schema, route and meter qualification, source redistribution review and
protected promotion. [Signed catalog contract](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/signed-model-catalog.md#publisher-source-and-validation)

## December 22 afternoon refresh

The [browser selection](model-coverage.md#inventory-refresh-2026-12-22-pm)
has 296 observations on 163 of 170 deployments. Four Alibaba routes use
plan credits and three NVIDIA routes use developer access. The draft
retains 406 observations on 204 of 213 deployments, including 54 historical
quotes. All prices below are USD per million tokens. The runtime rate
table remains unchanged.

### Bedrock Runtime in Oregon

The [AWS offer](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrockFoundationModels/20261221193148/us-west-2/index.json)
and the current regional price list agree on all 64 meter values.
Each cell lists input, output, cache read and 30-minute cache write in that
order. The break point uses input tokens. Each route links the exact SKUs.

| Profile | Service | Through 272,000 | From 272,001 |
|---|---|---|---|
| [`global.openai.gpt-6.1-terra`](models/amazon-bedrock/global.openai.gpt-6.1-terra.toml) | Standard | 1 / 5 / 0.05 / 1.25 | 2 / 7.5 / 0.1 / 2.5 |
| [`us.openai.gpt-6.1-terra`](models/amazon-bedrock/us.openai.gpt-6.1-terra.toml) | Standard | 1.1 / 5.5 / 0.055 / 1.375 | 2.2 / 8.25 / 0.11 / 2.75 |
| [`global.openai.gpt-6.2-sol`](models/amazon-bedrock/global.openai.gpt-6.2-sol.toml) | Standard | 2 / 10 / 0.1 / 2.5 | 4 / 15 / 0.2 / 5 |
| [`us.openai.gpt-6.2-sol`](models/amazon-bedrock/us.openai.gpt-6.2-sol.toml) | Standard | 2.2 / 11 / 0.11 / 2.75 | 4.4 / 16.5 / 0.22 / 5.5 |
| [`global.openai.gpt-6.2-astra`](models/amazon-bedrock/global.openai.gpt-6.2-astra.toml) | Standard | 8 / 40 / 0.4 / 10 | 16 / 60 / 0.8 / 20 |
| [`global.openai.gpt-6.2-astra`](models/amazon-bedrock/global.openai.gpt-6.2-astra.toml) | Ultrafast | 24 / 120 / 1.2 / 30 | 48 / 180 / 2.4 / 60 |
| [`us.openai.gpt-6.2-astra`](models/amazon-bedrock/us.openai.gpt-6.2-astra.toml) | Standard | 8.8 / 44 / 0.44 / 11 | 17.6 / 66 / 0.88 / 22 |
| [`us.openai.gpt-6.2-astra`](models/amazon-bedrock/us.openai.gpt-6.2-astra.toml) | Ultrafast | 26.4 / 132 / 1.32 / 33 | 52.8 / 198 / 2.64 / 66 |

[GPT-6.2 Astra](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-2-astra.md)
Ultrafast is priced at three times Standard through February 28, 2027.
AWS announces six times Standard from March 1. Check the effective regional
offer before adding a replacement tariff.

### Routed prices and cache writes

The [OpenRouter inventory](https://openrouter.ai/api/v1/models) and model
details agreed with at least one active endpoint per row in both passes.
The following three rates replace earlier observations, which remain in
the draft.

| Model | Selection | Input | Output | Cache read |
|---|---|---:|---:|---:|
| [`deepseek/deepseek-v4.1-flash-1214`](https://openrouter.ai/api/v1/models/deepseek/deepseek-v4.1-flash-1214/endpoints) | Browser | 0.034 | 0.46 | 0.009 |
| [`deepseek/deepseek-v4-pro`](https://openrouter.ai/api/v1/models/deepseek/deepseek-v4-pro/endpoints) | Draft only | 0.888188 | 1.5082 | 0.2 |
| [`z-ai/glm-5.3-flash`](https://openrouter.ai/api/v1/models/z-ai/glm-5.3-flash/endpoints) | Draft only | 0.11 | 0.6 | 0.02 |

[Xiaomi](https://mimo.mi.com/docs/en-US/price/pay-as-you-go.md) lists a
temporary cache write waiver in its pay-as-you-go terms. The three MiMo
V2.6 routes now show this note for overseas USD and mainland CNY quotes.
The terms provide no end date. Input, output and cache read rates on all
six quotes were checked against the regional tables. The separate question
of automatic cache activation remains open.

## December 22 inventory refresh

The [browser candidate](model-coverage.md#inventory-refresh-2026-12-22) has
280 dated observations across 157 of 163 routes. Three Alibaba plans use
credits and three hosted NVIDIA NIM routes use developer access. The draft
retains 387 observations across 198 of 206 routes, including 51 historical
quotes. Eight became historical in this review. The signed runtime price
set stays unchanged.

Amounts are USD per million tokens. A dash means no separate cache write
quote in this offer. Each row links to its exact route and source references.

| Route | Input | Output | Cache read | Write 5 min | Write 1 h |
|---|---:|---:|---:|---:|---:|
| [Claude Opus 5.6](models/anthropic/claude-opus-5-6.toml) | 4 | 20 | 0.20 | 5 | 8 |
| [Claude Sonnet 5.6](models/anthropic/claude-sonnet-5-6.toml) | 2 | 10 | 0.10 | 2.50 | 4 |
| [Bedrock US Opus 5.6](models/amazon-bedrock/us.anthropic.claude-opus-5-6.toml) | 4.40 | 22 | 0.22 | 5.50 | 8.80 |
| [Bedrock US Sonnet 5.6](models/amazon-bedrock/us.anthropic.claude-sonnet-5-6.toml) | 2.20 | 11 | 0.11 | 2.75 | 4.40 |
| [OpenRouter Opus 5.6](models/openrouter/anthropic-claude-opus-5.6.toml) | 4 | 20 | 0.20 | 5 | 8 |
| [OpenRouter Sonnet 5.6](models/openrouter/anthropic-claude-sonnet-5.6.toml) | 2 | 10 | 0.10 | 2.50 | 4 |
| [OpenRouter Kimi K3.1 Pro TEE](models/openrouter/moonshotai-kimi-k3.1-pro-tee.toml) | 4 | 20 | 0.40 | — | — |
| [OpenRouter GLM 5.3 TEE](models/openrouter/z-ai-glm-5.3-tee.toml) | 1.80 | 5.75 | 0.45 | — | — |
| [OpenRouter DeepSeek V4 Pro, draft](models/openrouter/deepseek-deepseek-v4-pro.toml) | 0.72346 | 1.5099 | 0.21 | — | — |
| [SubQ Savant 1.4](models/subq/subq-savant-1.4.toml), text / image | 0.05 / 0.10 | 0.25 | 0.005 | — | — |
| [SubQ Savant 1.5, draft](models/subq/subq-savant-1.5.toml), text / image | 0.05 / 0.10 | 0.25 | 0.005 | — | — |
| [OpenRouter Savant 1.5](models/openrouter/subquadratic-subq-savant-1.5.toml), text / image | 0.05 / 0.10 | 0.25 | 0.005 | — | — |

The [Claude pricing guide](https://platform.claude.com/docs/en/about-claude/pricing)
covers global inference. The [AWS price list](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrockFoundationModels/20261221193148/us-west-2/index.json)
covers standard on-demand US cross-Region inference from Oregon. OpenRouter
reports one-hour writes separately for six Claude routes, including both
input tiers of [Haiku 5.5](models/openrouter/anthropic-claude-haiku-5.5.toml).
The inventory check distinguishes durations and image input when comparing rates.

[SubQ](https://docs.subq.ai/using-the-api/models/) discounts both direct models
by 50% through December 27 at 11:59 PM PST. The exclusive cutoff is
2026-12-28T08:00:00Z. Reasoning counts as output in a shared 4,000,000-token
window. [OpenRouter Savant 1.5](https://openrouter.ai/api/v1/model/subquadratic/subq-savant-1.5)
quotes the same prices independently and gives a 4,194,304-token context
with a 32,768-token output cap including reasoning. The direct offer's
end time applies only to the direct routes.

Two detail responses initially disagreed with the list and endpoint feeds.
On recheck the [DeepSeek V4 Pro](https://openrouter.ai/api/v1/model/deepseek/deepseek-v4-pro)
input rate matched at 0.72346 and the Savant 1.5 image rate matched at 0.10.
The MiniMax M3.1 Flash headline switched windows within its existing schedule.

## December 21 inventory refresh

The [public selection](model-coverage.md#inventory-refresh-2026-12-21)
has 271 observations for 148 of 154 routes. Six use non-metered access
descriptions. The full draft has 368 observations for 188 of 196 routes.
It retains 43 superseded records, including eight replaced in this review.
The figures below are dated USD per million tokens. They remain outside
runtime billing.

| Exact route | Input | Output | Cache read |
|---|---:|---:|---:|
| [OpenRouter Inkling 2 Small TEE](models/openrouter/thinkingmachines-inkling-2-small-tee.toml) | 0.30 | 1.00 | 0.03 |
| [OpenRouter Amazon Ergo 1.0](models/openrouter/amazon-ergo-1.0.toml) | 1.00 | 3.00 | 0.03 |
| [OpenRouter DeepSeek V4 Pro](models/openrouter/deepseek-deepseek-v4-pro.toml) | 0.888188 | 1.5082 | 0.20 |
| [OpenRouter DeepSeek V4.1 Flash](models/openrouter/deepseek-deepseek-v4.1-flash.toml) | 0.13 | 0.59 | 0.002 |
| [OpenRouter Kimi K3.1 Pro](models/openrouter/moonshotai-kimi-k3.1-pro.toml) | 0.2298 | 8.991 | 0.17205 |
| [OpenRouter Nemotron 3.5 Lightning](models/openrouter/nvidia-nemotron-3.5-lightning.toml) | 0.025 | 0.10 | 0.005 |
| [OpenRouter GLM-5.3](models/openrouter/z-ai-glm-5.3.toml) | 0.0774 | 1.554 | 0.0765 |
| [SubQ Savant 1.4 text](models/subq/subq-savant-1.4.toml) | 0.10 | 0.50 | 0.01 |
| [SubQ Savant 1.4 image](models/subq/subq-savant-1.4.toml) | 0.20 | 0.50 | 0.01 |

[SubQ](https://docs.subq.ai/using-the-api/models/) now quotes paid rates
for Savant 1.4. Reasoning counts as output. Both input types use the same
output and cached input prices. The free preview records remain historical.

The [MiniMax M3.1 Flash offer](https://openrouter.ai/api/v1/model/minimax/minimax-m3.1-flash)
has two unchanged daily windows. Its headline switched to the daytime rate.
The checker accepts either complete quote, verifies each timed override
and rejects mixtures of meters from different windows.

The [Alibaba quota guide](https://www.alibabacloud.com/help/en/model-studio/token-plan-usage-quota)
gives a night window from 22:00 to 08:00 the following day (UTC+8) for Qwen3.8
Max and Flash. The [Personal Edition](https://www.alibabacloud.com/help/en/model-studio/token-plan-personal-overview)
specifies a limited-time 60% discount. The [Team Edition](https://www.alibabacloud.com/help/en/model-studio/token-plan-team-overview)
does not confirm that percentage. The browser limits the offer to the two
Personal Edition models. Credit consumption depends on the model, tokens,
thinking mode and tools. The plans do not publish fixed per-token rates.

## December 20 inventory refresh

The [browser selection](model-coverage.md#inventory-refresh-2026-12-20)
shows 270 observations for 147 of 153 routes. The draft retains 359
observations for 187 of 195, including 35 superseded quotes.
The amounts below are USD per million tokens. A dash indicates that the
listing does not quote that meter. The signed setup and its prices are unchanged.

| Deployment | Input | Output | Cache read |
|---|---:|---:|---:|
| [DeepInfra Muse Glimmer 1.5 30B](models/deepinfra/meta-models-muse-glimmer-1.5-30b.toml) | 0.30 | 1.20 | 0.04 |
| [OpenRouter Muse Glimmer 1.5](models/openrouter/meta-muse-glimmer-1.5.toml) | 0.30 | 1.20 | 0.04 |
| [OpenRouter Kimi K3 TEE](models/openrouter/moonshotai-kimi-k3-tee.toml) | 1.85 | 9.50 | 0.140045 |
| [OpenRouter INTELLECT-4](models/openrouter/prime-intellect-intellect-4.toml) | 0.10 | 0.40 | 0.01 |
| [OpenRouter INTELLECT-4 free](models/openrouter/prime-intellect-intellect-4-free.toml) | 0 | 0 | — |
| [OpenRouter Qwen4 35B A3B](models/openrouter/qwen-qwen4-35b-a3b.toml) | 0.02 | 0.15 | — |

The former Qwen quote of 0.06 input, 0.36 output and 0.003 cache read
remains in the draft. Some endpoints still report automatic caching.
The current listing supplies no common cache-read price.

Three unchanged DeepInfra Standard quotes have separate public confirmations.
The [Nemotron 3.5 Super VL](https://api.deepinfra.com/models/nvidia/NVIDIA-Nemotron-3.5-Super-VL),
[gpt-oss-120b](https://api.deepinfra.com/models/openai/gpt-oss-120b) and
[GLM-5.3 Flash](https://api.deepinfra.com/models/zai-org/GLM-5.3-Flash)
records confirm the input, output and cached fractions. The cached rates are
0.02, 0.0185 and 0.03 respectively. The browser policy binds the complete
normalized quote to a model-specific API capture. This keeps the bulk feed
private to the review and preserves the original billing references.

Six selected routes have documented billing terms without a token rate.
On the three [Alibaba Singapore Token Plan](https://www.alibabacloud.com/help/en/model-studio/token-plan-usage-quota)
routes, input, cached and output tokens consume plan credits. Exhausting
the plan and usage packs blocks calls. No automatic pay-as-you-go
conversion occurs. A credit example for another Qwen model cannot
establish the cost of these three IDs.

[NVIDIA Developer Program](https://developer.nvidia.com/nim) access covers
development and testing on the three hosted NIM routes at no charge.
Production terms depend on the deployment. The browser can filter each
billing arrangement separately. These entries have no numeric price,
participate in no lowest-price comparison and leave runtime rates unchanged.
Two additional draft gaps involve excluded endpoints.

## December 18 inventory refresh

The [browser candidate](model-coverage.md#inventory-refresh-2026-12-18)
includes 262 observations for 139 of 148 routes. The draft retains 353
observations for 182 of 190 routes, including 34 superseded quotes.
The refresh adds seven observations for six new routes and twelve for
eleven existing OpenRouter IDs. Historical quotes remain in the draft.
The 31 normalized rate candidates and the signed setup are unchanged.

The table gives USD per million tokens at capture time. A slash separates
service classes in the order shown. Daily windows use UTC.

| Provider and scope | Input | Output | Cache read |
|---|---:|---:|---:|
| [Gemini Helium](models/gemini/gemini-helium.toml), standard paid | 1.50 | 7.50 | 0.075 |
| [OpenRouter Gemini Helium](models/openrouter/google-gemini-helium.toml) | 1.50 | 7.50 | 0.075 |
| [OpenRouter DeepSeek V4.1 Flash 1214 TEE](models/openrouter/deepseek-deepseek-v4.1-flash-1214-tee.toml) | 0.55 | 1.40 | 0.077 |
| [OpenRouter Nex-IC](models/openrouter/nex-agi-nex-ic.toml) | 0.60 | 2.40 | 0.012 |
| [Fireworks MiniMax M3.1 Flash](models/fireworks-ai/accounts-fireworks-models-minimax-m3p1-flash.toml), Standard / Priority | 0.15 / 0.225 | 0.60 / 0.90 | 0.015 / 0.0225 |
| [Together DeepSeek V4.1 Flash 1214 Fast](models/togetherai/deepseek-ai-deepseek-v4.1-flash-1214-fast.toml) | 0.48 | 1.92 | 0.0096 |
| [OpenRouter MiniMax M3.1 Flash](models/openrouter/minimax-minimax-m3.1-flash.toml), 15:00–01:00 / 01:00–15:00 | 0.075 / 0.15 | 0.30 / 0.60 | 0.0075 / 0.015 |

## December 17 review

The [browser candidate](model-coverage.md#provider-review-2026-12-17)
shows 255 observations for 133 of 142 deployments. The full draft retains
333 observations for 176 of 184. All 26 new observations are for inspection
only. The normalized schedule still has 31 rate candidates, 29 of them in
the browser selection. The signed setup has no rates.

Amounts below are per million tokens. A dash means the listing omitted
that meter. Standard OpenRouter prices reflect the observed routing offer.
Individual upstream endpoints and promotions can change the charge.

| Provider and scope | Unit | Input | Output | Cache read |
| --- | --- | ---: | ---: | ---: |
| [Fireworks MiniMax M4](https://docs.fireworks.ai/serverless/pricing), Standard / Priority | USD | 0.80 / 1.20 | 3.10 / 4.65 | 0.05 / 0.075 |
| [OpenRouter Mistral 5 Flash](https://openrouter.ai/mistralai/mistral-5-flash), 50% discount | USD | 0.105 | 0.30 | 0.0125 |
| [OpenRouter Mistral 5 Nano](https://openrouter.ai/mistralai/mistral-5-nano), 50% discount | USD | 0.0525 | 0.15 | 0.00625 |
| [OpenRouter Muse Ember 1.1](https://openrouter.ai/api/v1/model/meta/muse-ember-1.1), paid ID | USD | 0.07 | 0.35 | 0.002 |
| [Tencent DeepSeek Flash 1214](https://cloud.tencent.com/document/product/1823/130055), off peak / peak | CNY | 1 / 2 | 4 / 8 | 0.02 / 0.04 |
| [Together DeepSeek Flash 1214](https://docs.together.ai/docs/serverless/models), Standard | USD | 0.24 | 0.96 | 0.0048 |
| [Together DeepSeek Flash 1214 Spot](https://docs.together.ai/docs/serverless/models) | USD | 0.06 | 0.24 | — |
| [Z.ai GLM-5.3-FlashX-Legal](https://docs.z.ai/guides/overview/pricing) | USD | 0.37 | 1.25 | 0.075 |

Three existing OpenRouter quotes changed. The following values show the
December 15 and December 17 observations in USD per million tokens.

| Model | Input | Output | Cache read |
| --- | ---: | ---: | ---: |
| [DeepSeek V4.1 Flash 1214](https://openrouter.ai/api/v1/model/deepseek/deepseek-v4.1-flash-1214) | 0.15 / 0.30 → 0.034 | 0.60 / 1.20 → 0.46 | 0.003 / 0.006 → 0.009 |
| [Juice 1](https://openrouter.ai/api/v1/models/juice/juice-1/endpoints) | 4 → 3.20 | 22 → 17.60 | — |
| [Qwen4 35B A3B](https://openrouter.ai/api/v1/model/qwen/qwen4-35b-a3b) | 0.024 → 0.02 | 0.144 → 0.15 | 0.0012 → — |

The DeepSeek listing dropped its weekday overrides. The first pair in each
cell represents the previous off-peak and peak rates. The Juice endpoint
showed a 20% discount. Qwen's missing cache rate remains unknown.
All four older quotes remain in the draft. There is no published instant
for any transition.

The [bulk listing](evidence/openrouter-public-inventory-recheck-2026-12-17.json)
also changed seven draft quotes outside the browser selection. Each cell
shows the previous and current USD price per million tokens.

| OpenRouter draft | Input | Output | Cache read |
| --- | ---: | ---: | ---: |
| [DeepSeek V4 Pro](models/openrouter/deepseek-deepseek-v4-pro.toml) | 0.70656 → 0.84347 | 1.5357 → 1.5381 | 0.21 → 0.20 |
| [DeepSeek V4.1 Flash](models/openrouter/deepseek-deepseek-v4.1-flash.toml) | 0.0503 → 0.05 | 0.48 | 0.018 |
| [Kimi K3.1 Pro](models/openrouter/moonshotai-kimi-k3.1-pro.toml) | 0.253 → 0.207 | 8.10 | 0.18 → 0.155 |
| [Nemotron 3.5 Lightning](models/openrouter/nvidia-nemotron-3.5-lightning.toml) | 0.06 → 0.03 | 0.16 → 0.15 | 0.03 → 0.006 |
| [Qwen3.8 Flash](models/openrouter/qwen-qwen3.8-flash.toml) | 0.15 | 0.47 | 0.016 |
| [HY4](models/openrouter/tencent-hy4.toml) | 0.834 → 0.417 | 2.501 → 1.2505 | 0.042 → 0.021 |
| [GLM-5.3 Flash](models/openrouter/z-ai-glm-5.3-flash.toml) | 0.0356 → 0.074 | 0.0784 → 0.24 | 0.03 → 0.02 |

Single amounts stayed the same. Qwen3.8 Flash added a cache write price
of 0.20. MiniMax M3.1 Flash still follows its two recorded UTC windows.

Six other drafts now specify the last input length billed at the base rate.
The [OpenRouter override rule](https://openrouter.ai/docs/guides/overview/models#pricing-overrides)
applies the higher tier strictly above 100,000 tokens for Claude Haiku 5.5,
200,000 for Grok 4.7 and 272,000 for GPT-6 Luna, GPT-6.1 Terra, GPT-6.2
Astra and GPT-6.2 Sol. The amounts and first token of each higher tier
are unchanged. The prior unbounded observations remain in the draft.

## December 15 follow-up

The [later inventory review](model-coverage.md#public-inventory-follow-up-2026-12-15)
adds two OpenRouter observations. The draft now has 307 observations for
168 of 176 deployments. The public browser includes 250 observations
for 129 of 138 deployments. Signed setup 1/4 contains zero price rows.

| Routed listing | USD per million input tokens | USD per million output tokens | USD per million cached input tokens |
| --- | ---: | ---: | ---: |
| [Qwen3.8 Flash Next](https://openrouter.ai/api/v1/model/qwen/qwen3.8-flash-next) | 0.15 | 0.50 | 0.03 |
| [Juice 1](https://openrouter.ai/api/v1/model/juice/juice-1) | 4 | 22 | Unreported |

Both records use standard routing with no fixed upstream. The two quotes
remain observation-only. The normalized price list is unchanged.

## December 15 review

The [reviewed inventory](model-coverage.md#provider-review-2026-12-15)
has 305 observations for 166 of 174 draft deployments. The public build
includes 248 observations for 127 of 136 selected deployments. Three
Alibaba, three NVIDIA and three DeepInfra deployments have no public rate
in this build. Ten DeepInfra deployments have partially publishable data,
including the three with no public rate. The bulk API price feed remains
outside the distribution. Missing prices must never imply free usage.

Preserve native credits, quantity denominators, context tiers, service
classes, cache and reasoning meters and validity dates. A calendar date
does not supply an exact UTC instant. Provider evidence and an operator's
applicable tariff have different roles. See the
[comparison](../docs/reference/publisher-cli.md#compare-a-candidate-with-the-client)
for the subset eligible for signed price review.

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
| `superseded_by` | For an inspection-only quote, reference the evidence ID of a later inspection-only quote on the same deployment in the same unit. This keeps the old price in the draft and omits it from the public build and current inventory checks without inferring a billing cutoff. |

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

## GPT-6.3 Astra

The 2026-12-12 update adds eight observations across four deployments. The
draft now has 259 observations covering 141 of 149 deployments. Each pair
below gives USD per million tokens for up to 272,000 input tokens and for
272,001 or more, in that order.

| Serving scope | Input | Output | Cache read | Cache write, 30 min | Cache write, 12 h |
| --- | ---: | ---: | ---: | ---: | ---: |
| [OpenAI Standard](https://developers.openai.com/api/docs/models/gpt-6.3-astra) | 8 / 16 | 40 / 60 | 0.40 / 0.80 | 10 / 20 | 20 / 40 |
| [Bedrock Standard, US](models/amazon-bedrock/us.openai.gpt-6.3-astra.toml) | 8.80 / 17.60 | 44 / 66 | 0.44 / 0.88 | 11 / 22 | — |
| [Bedrock Standard, global](models/amazon-bedrock/global.openai.gpt-6.3-astra.toml) | 8 / 16 | 40 / 60 | 0.40 / 0.80 | 10 / 20 | — |

OpenAI applies the selected tier to the entire request. The observations cover
Standard processing on the global endpoint. [Other processing tiers and regional premiums](https://developers.openai.com/api/docs/pricing)
have separate terms. A minute of [audio input](https://developers.openai.com/api/docs/guides/audio-understanding)
occupies about 600 context tokens and counts as 1,200 billable input tokens.
The billable count already includes the multiplier.

The [AWS model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-3-astra.html)
defines both context tiers and lists only 30-minute cache writes. The
[Oregon price list](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrockFoundationModels/20261212000453/us-west-2/index.json)
corroborates all 16 meter prices. Confirm tier settlement against usage before
admission. Cache retention conditions keep the direct and Bedrock rates out
of v1 billing.

The [OpenRouter model record](https://openrouter.ai/api/v1/model/openai/gpt-6.3-astra) quotes the
same input, output and cache read amounts as OpenAI Standard. Its listed
cache write costs 10 / 20 USD per million tokens. The
[override threshold](https://openrouter.ai/docs/guides/overview/models#pricing-overrides)
is exclusive. Both observations stay inspection-only because the upstream
is unpinned. The [listing](https://openrouter.ai/openai/gpt-6.3-astra) also
quotes USD 0.01 per web search call.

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
