# Direct and hosted model coverage

## Public inventory follow-up 2026-12-15

At 22:15 UTC on December 15 (December 16 in Istanbul), the local browser
candidate covered **138 deployments from 20 providers**. Two OpenRouter
listings appeared after the 15:20 UTC review. The candidate retains all
136 prior deployments. The [historical comparison pins](../test/fixtures/catalog-comparison-v1/1-3/pins.json)
keep the two additions separate from the historical client and the
[stable 1/3 release](../releases/stable/README.md). Stable 1/4 includes
both additions in the reviewed setup. The full draft has
176 rows, including 38 outside the selection.

| OpenRouter deployment | Context | Maximum output | Advertised inputs and controls |
| --- | ---: | ---: | --- |
| [Qwen3.8 Flash Next](https://openrouter.ai/api/v1/model/qwen/qwen3.8-flash-next) | 262,144 | 32,768 | Text, image and video input, structured output and reasoning. The listing indicates optional reasoning with a token budget but gives no effort list or budget range. |
| [Juice 1](https://openrouter.ai/api/v1/model/juice/juice-1) | 32,000 | 28,800 | Text and image input. [MagicPath's design model](https://openrouter.ai/juice/juice-1) returns an HTML page. |

Both listings omit tools from their supported parameters. Tool calling,
streaming and cache controls remain unverified on these routes. The
[reasoning guide](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens)
explains OpenRouter's controls. Keep EVREN's Qwen tool proof and effort
aliases specific to EVREN. The [prices](pricing-observations.md#december-15-follow-up)
are routed observations. A third listing,
[ScaleDown Toolcall Fast](https://openrouter.ai/scaledown/toolcall-fast:free),
only returns tool calls. It cannot generate a text reply.

### Checks across all 20 providers

The [offline inventory checker](../scripts/check_public_inventory.py)
matched 471 fields across 5 EVREN, 13 DeepInfra and 6 OpenRouter deployments
using fresh public responses. The [capture procedure](#provider-review-2026-12-15)
keeps bulk data outside the repository. The remaining checks used public
model cards, documentation, release notes or listings. They cover the
selected routes. They cannot establish account access, runtime conformance
or every provider's effective rate. No authenticated requests or inference
calls were made for this follow-up.

| Provider | Observations |
| --- | --- |
| [Alibaba](https://www.alibabacloud.com/help/en/model-studio/qwen-code) | The Singapore Token Plan example still names all three selected Qwen IDs. |
| [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/models-api-compatibility.html) | All 28 IDs appear on the linked model cards. Devstral 2 and Qwen3 Coder 480B remain legacy models, recorded as deprecated. |
| [Anthropic](https://platform.claude.com/docs/en/about-claude/model-deprecations) | The lifecycle table includes all eight IDs. The [latest changes](https://platform.claude.com/docs/en/release-notes/overview) concern tracing and managed agents. |
| [DeepInfra](https://api.deepinfra.com/models/list) | All 13 selected IDs remain listed without deprecation or replacement. HappyWan generates video and Nemotron 3.5 Decision scores options. |
| [DeepSeek](https://api-docs.deepseek.com/updates/) | The current Flash 1214 checkpoint still uses `deepseek-flash`. Both selected IDs appear in [pricing](https://api-docs.deepseek.com/quick_start/pricing/). |
| [EVREN](https://api.ssyz.org.tr/api/v1/public/llm-stats) | The five concrete chat and vision chat IDs remain listed. The `auto` alias stays outside the selection. |
| [Fireworks](https://docs.fireworks.ai/serverless/pricing) | The four selected deployments still have individual model pages. The separate gpt-oss route remains excluded. |
| [Gemini](https://aistudio.google.com/docs/models) | All seven selected IDs remain listed. [Decision 2 and Lyria 4](https://aistudio.google.com/docs/changelog) serve decision scoring and music generation. |
| [Meta](https://dev.meta.ai/docs/choose-a-model) | All six selected Muse IDs appear. The December 16 contributor-mode cutoff concerns separate variants. |
| [MiniMax](https://platform.minimax.io/docs/guides/text-models-matrix) | The text model comparison covers all five selected IDs. |
| [Moonshot AI](https://platform.kimi.ai/docs/pricing/chat) | The three K3 routes remain listed. The announced retirement concerns K2. |
| [NVIDIA](https://integrate.api.nvidia.com/v1/models) | The three selected IDs remain listed. The excluded Nemotron 3 Super is absent. [Decision 8B](https://developer.nvidia.com/blog/nvidia-nemotron-3-5-decision-brings-fast-accurate-decisions-to-ai-agents/) scores alternatives. |
| [OpenAI](https://developers.openai.com/api/docs/models/all) | All 13 IDs appear. GPT-6.3 Astra remains the latest general release in the [changelog](https://developers.openai.com/api/docs/changelog). |
| [OpenRouter](https://openrouter.ai/api/v1/models) | All 42 draft IDs appear with no expiration date. The browser publishes only the six individually reviewed lookups. |
| [SubQ](https://docs.subq.ai/using-the-api/models/) | Savant 1.4 remains the selected chat model. |
| [Tencent TokenHub](https://cloud.tencent.com/document/product/1823/130079) | The protocol matrix names all four selected IDs, including the direct-supply DeepSeek alias. |
| [Together AI](https://docs.together.ai/docs/serverless/models) | Twelve IDs remain in the serverless list. [Qwen3.8 Flash and Qwen4 Max](https://docs.together.ai/docs/deprecations) are already marked deprecated for December 18 removal. |
| [xAI](https://docs.grok.com/developers/models) | All six Grok IDs still have individual model pages. |
| [Xiaomi](https://mimo.mi.com/docs/en-US/api/chat/openai-api-post) | The chat documentation names the three MiMo V2.6 IDs. |
| [Z.ai](https://docs.z.ai/guides/overview/pricing) | All four selected GLM IDs and their listed input, cache-read and output rates match. |

## Provider review 2026-12-15

The reviewed build has 20 providers and 136 deployments. A deployment
identifies a provider, route and exact upstream model ID. Of the 174 draft
deployments, 38 stay outside this distribution. The reviewed client setup
agrees with the browser on all 136 rows. The deployed browser had 111 at
the time of review. See the [comparison](../docs/reference/publisher-cli.md#compare-a-candidate-with-the-client)
and [browser policy](browser-publication.toml).

| Provider | New deployments since December 12 |
| --- | --- |
| [DeepInfra](models/deepinfra/) | DeepSeek V4.1 Flash 1214, Ling 3.2 Flash, Qwen4 35B A3B |
| [Fireworks](models/fireworks-ai/) | DeepSeek V4.1 Flash 1214 |
| [Meta](models/meta/) | Muse Ember 1.1, Spark 1.1 and 1.2 |
| [MiniMax](models/minimax/) | DeepSeek Flash and MiniMax M4 Highspeed |
| [Moonshot](models/moonshotai/) | Kimi K3.1 Pro Highspeed |
| [OpenRouter](models/openrouter/) | DeepSeek V4.1 Flash 1214, Muse Ember 1.1 free and Qwen4 35B A3B |
| [Tencent TokenHub](models/tencent-tokenhub/) | DeepSeek Flash and MiniMax M4 Highspeed |
| [Together](models/togetherai/) | DeepSeek Flash 1017 Spot, Muse Glimmer 30B, Muse Spark Open 816B, HY4 and Inkling 2 Small |
| [xAI](models/xai/) | Grok 4.20 reasoning and non-reasoning, 4.3, 4.5 and 4.6 |

Authorized, read-only listings for [EVREN](evren-qualification.md),
[Meta](https://dev.meta.ai/docs/choose-a-model), [SubQ](https://docs.subq.ai/using-the-api/models/)
and [xAI](https://docs.grok.com/developers/rest-api-reference/inference/models)
informed the review. Keep aliases, other endpoints and account-specific
access separate from public chat deployments. Savant 1.4 remains the
SubQ chat model. Account listing alone does not establish a tool round
trip, a billable rate or a successful inference.

The [inventory checker](../scripts/check_public_inventory.py) compared 441
fields across 5 EVREN, 13 DeepInfra and 4 OpenRouter deployments with no
mismatches. To repeat this check, store each public response listed in
`SOURCES` outside the repository under the lowercase SHA-256 of its URL
encoded as UTF-8, without a file extension. Run
`python3 -B scripts/check_public_inventory.py curation "$captures"`.
The checker is offline. Report differences for review. Never copy bulk
responses, authentication data or account listings into browser assets.

## GPT-6.3 Astra update — 2026-12-12

All four public routes have a 1,050,000-token context window. Each record uses the
limits and features of its serving platform.

| Provider and route | Model ID | Maximum output | Audio input |
| --- | --- | ---: | --- |
| OpenAI Responses | [`gpt-6.3-astra`](models/openai/gpt-6.3-astra.toml) | 128,000 | Yes |
| OpenRouter Chat Completions | [`openai/gpt-6.3-astra`](models/openrouter/openai-gpt-6.3-astra.toml) | 128,000 | Advertised |
| Bedrock Runtime Responses, US | [`us.openai.gpt-6.3-astra`](models/amazon-bedrock/us.openai.gpt-6.3-astra.toml) | 130,000 | No |
| Bedrock Runtime Responses, global | [`global.openai.gpt-6.3-astra`](models/amazon-bedrock/global.openai.gpt-6.3-astra.toml) | 130,000 | No |

- [OpenAI](https://developers.openai.com/api/docs/models/gpt-6.3-astra) caps input
  at 922,000 tokens. The v1 contract carries context and output limits only.
  Omit fixed effort when using persistent reasoning. Responses supports
  [automatic and explicit caching](https://developers.openai.com/api/docs/guides/prompt-caching).
- The [OpenRouter model record](https://openrouter.ai/api/v1/model/openai/gpt-6.3-astra) advertises
  five effort levels and audio input. The [routed offer](https://openrouter.ai/openai/gpt-6.3-astra)
  can use different upstream endpoints. Confirm features for the selected endpoint.
- [Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-3-astra.html)
  requires a cross-Region profile on Runtime. From Oregon, the US profile
  routes to Oregon, Ohio or N. Virginia. The global profile permits worldwide
  routing. AWS documents JSON Schema for non-streaming calls. The
  [Responses guide](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-responses-api.html)
  describes client-side tools generally. Exact tool support and effort values
  remain unverified for these profiles.

The [tariff review](pricing-observations.md#gpt-63-astra) covers
both context tiers. The [browser policy](browser-publication.toml) includes
these four deployments, bringing the public selection to 111. Account access,
live conformance and billing still need qualification before client activation.
Google Cloud lists GPT-6.3 Astra among its
[partner models](https://docs.cloud.google.com/gemini/platform/models/partner-models/use-partner-models).
That service uses separate endpoints from the catalog's [Gemini API](providers/gemini.toml).

## Initial expansion — 2026-12-06

The [initial shortlist](initial-catalog.md) prioritized continuity for four
built-in providers and the EVREN qualification case. This expansion adds
public text-generation and agent models from the providers' own catalogs,
with hosted routes where the serving platform lists an exact model ID. The
[model records](models) and [dated evidence](evidence) are the source of truth
for full IDs and coverage. These remain drafts for review under the
[Relavium release gates](https://github.com/HodeTech/Relavium/blob/development/docs/roadmap/phases/mvp-9.md#decisions-and-release-gates).

## Built-in providers

| Provider | Expansion | Source |
| --- | --- | --- |
| [Anthropic](models/anthropic) | Adds Fable 5.2 alongside Opus, Sonnet and Haiku 5.5. Adds active predecessor IDs for Fable 5.1 and 5, Opus 5 and Sonnet 5 for workflow continuity. | [Current lineup](https://platform.claude.com/docs/en/models/overview) · [Lifecycle table](https://platform.claude.com/docs/en/about-claude/model-deprecations) |
| [OpenAI](models/openai) | Adds GPT‑6.1 Terra and Sol, GPT‑6 Astra and Sol, the GPT‑5.6 Sol/Terra/Luna trio, GPT‑5.5 and GPT‑5.4 mini on the existing Responses route. The model records preserve the first three picks as well. | [Model inventory](https://developers.openai.com/api/docs/models/all) |
| [Google Gemini API](models/gemini) | Adds the stable Gemini 3.8 Flash, 3.6 Flash, 3.5 Flash-Lite and 3.1 Flash-Lite choices alongside the three Gemini 4 picks. | [Model inventory](https://aistudio.google.com/docs/models) |

Dedicated image generation, audio and realtime, embeddings, restricted
model programs and retired models are outside this chat source batch. Keep
a distinct qualification path for new modalities and a lifecycle record
for a previously admitted ID. For example, Google marks Gemini 4 Argon
deprecated and documents automatic routing to Carbon. [Gemini 4 Argon lifecycle](https://aistudio.google.com/docs/models/gemini-4-argon)

## Amazon Bedrock

The first batch used Amazon Ergo as the initial model on the Oregon
Bedrock Runtime Chat Completions route. The audit expanded that route and
added separate protocol and endpoint routes under the existing
[`amazon-bedrock` definition](providers/amazon-bedrock.toml). The
[Bedrock model records](models/amazon-bedrock) use the exact AWS IDs.
Admission requires the model's API, endpoint, source Region, inference
profile and credential mode to agree. Review the AWS
[API compatibility matrix](https://docs.aws.amazon.com/bedrock/latest/userguide/models-api-compatibility.html),
[endpoint availability](https://docs.aws.amazon.com/bedrock/latest/userguide/models-endpoint-availability.html)
and the individual model cards in the evidence records.

| Draft route | Protocol and model coverage | Connection and qualification |
| --- | --- | --- |
| `default` | Runtime Chat Completions at `/openai/v1`. Ergo, gpt-oss, Grok, Kimi, GLM, Nemotron, MiniMax, Qwen3 Coder 480B, DeepSeek V3.2 and Mistral models. | Bearer Bedrock API key. Preserve Ergo's global profile and use the documented US profile or in-Region ID for each new model. [Chat Completions API](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-chat-completions.html) |
| `messages` | Runtime Anthropic Messages at `/anthropic/v1`. Fable 5.2 and Claude Opus, Sonnet and Haiku 5.5. | A Bedrock API key in the `x-api-key` header and the Anthropic API version header. Each model uses its US geographic inference profile. Confirm Claude account access. [Messages API](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-messages-api.html) |
| `responses` | Runtime OpenAI Responses at `/openai/v1`. GPT‑6.3 Astra, GPT‑6.1 Sol, GPT‑6 Astra, Sol and Luna, and GPT‑5.6 Terra. | Bearer Bedrock API key and US geographic inference profiles. GPT‑6.3 Astra also has a separate global profile. Qualify stateless requests with `store: false`, tool continuation and final usage. AWS enables response storage by default. [Responses API](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-responses-api.html) |
| `mantle-openai-chat` | Mantle Chat Completions at `/openai/v1`. Gemma 4 31B and 26B-A4B use this prefix in Oregon. | Bearer Bedrock API key and the Mantle service origin. Review project access, quotas and retention on the selected endpoint. [Gemma 4 model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-google-gemma-4-31b.html) |
| `mantle-chat` | Mantle Chat Completions at `/v1`. Qwen3 Coder Next uses Mantle in Oregon. | Bearer Bedrock API key. The Oregon Runtime endpoint lacks this model. Qualify the Mantle base path and service permissions. [Qwen3 Coder Next model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-qwen-qwen3-coder-next.html) |

The draft uses static model records on all Bedrock routes. Runtime's
OpenAI-compatible API lacks `GET /models`. AWS model listing and inference
profile checks use separate control-plane operations. Verify account
entitlements, IAM permissions, active lifecycle, and the permitted serving
geography. The Oregon source endpoint and the inference profile determine
different parts of where a request goes. Verify both before granting
dispatch. [Cross-Region inference](https://docs.aws.amazon.com/bedrock/latest/userguide/cross-region-inference.html) ·
[Model lifecycle](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle.html)

AWS documents Nova 2 Lite and Meta Llama 4 Maverick on Runtime via Invoke
and Converse. Those native operations need their own protocol and
authentication qualification. The catalog has OpenRouter draft routes for
[Nova 2 Lite](models/openrouter/amazon-nova-2-lite-v1.toml) and
[Llama 4 Maverick](models/openrouter/meta-llama-llama-4-maverick.toml).
[Nova 2 Lite model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-2-lite.html) ·
[Llama 4 Maverick model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-meta-llama-4-maverick-17b-instruct.html)

## Other model operators and serving platforms

The table lists representative coverage. A provider link opens its
connection definition and a serving-platform link opens its model drafts.

| Family | Official model operator route | Hosted alternatives staged |
| --- | --- | --- |
| Grok | [xAI](providers/xai.toml) · Grok 4.7 | [OpenRouter](models/openrouter/x-ai-grok-4.7.toml), [Amazon Bedrock](models/amazon-bedrock/us.xai.grok-4.7.toml) |
| Kimi | [Moonshot AI](providers/moonshotai.toml) · K3.1 Pro, K3 | [OpenRouter](models/openrouter/moonshotai-kimi-k3.1-pro.toml), [Together AI](models/togetherai/moonshotai-kimi-k3.1-pro.toml), [DeepInfra](models/deepinfra/moonshotai-kimi-k3.1-pro.toml), [Fireworks AI](models/fireworks-ai/accounts-fireworks-models-kimi-k3p1-pro.toml), [Amazon Bedrock](models/amazon-bedrock/us.moonshotai.kimi-k3.1.toml) |
| GLM | [Z.AI](providers/zai.toml) · 5.4, 5.3, Flash, FlashX | [OpenRouter](models/openrouter/z-ai-glm-5.3.toml), [Together AI](models/togetherai/zai-org-glm-5.3.toml), [Fireworks AI](models/fireworks-ai/accounts-fireworks-models-glm-5p3.toml), [DeepInfra](models/deepinfra/zai-org-glm-5.3-flash.toml), [Amazon Bedrock](models/amazon-bedrock/us.zai.glm-5.4.toml) |
| SubQ | [SubQ](providers/subq.toml) · Savant 1.4 preview | Direct route in this batch |
| Meta Muse and Llama | [Meta Model API](providers/meta.toml) · Muse Wonder, Spark and Ember | OpenRouter [Muse](models/openrouter/meta-muse-wonder.toml) and [Llama 4 Maverick](models/openrouter/meta-llama-llama-4-maverick.toml) |
| MiniMax | [MiniMax](providers/minimax.toml) · M4, M3.1 Flash, M3 | [OpenRouter](models/openrouter/minimax-minimax-m4.toml), [Together AI](models/togetherai/minimaxai-minimax-m3.1-flash.toml), [DeepInfra](models/deepinfra/minimaxai-minimax-m3.toml), [Amazon Bedrock](models/amazon-bedrock/minimax.minimax-m2.5.toml) |
| Amazon | [Amazon Bedrock](#amazon-bedrock) · Ergo 1.0 global inference profile | OpenRouter [Ergo 1.0](models/openrouter/amazon-ergo-1.0.toml) and [Nova 2 Lite](models/openrouter/amazon-nova-2-lite-v1.toml) |
| NVIDIA Nemotron | [NVIDIA NIM](providers/nvidia.toml) · 3 Ultra, 3 Super, 3.5 Super VL and Lightning | [OpenRouter](models/openrouter/nvidia-nemotron-3.5-super-vl.toml), [Together AI](models/togetherai/nvidia-nvidia-nemotron-3.5-super-vl.toml), [DeepInfra](models/deepinfra/nvidia-nvidia-nemotron-3.5-super-vl.toml), [Amazon Bedrock](models/amazon-bedrock/nvidia.nemotron-super-3-120b.toml) |
| Tencent Hunyuan | [Tencent Cloud TokenHub Singapore](providers/tencent-tokenhub.toml) · HY4, HY4 Flash | [OpenRouter](models/openrouter/tencent-hy4.toml) |
| Xiaomi MiMo | [Xiaomi](providers/xiaomi.toml) · V2.6 Pro, Flash and Pro Ultraspeed | [OpenRouter](models/openrouter/xiaomi-mimo-v2.6-pro.toml) |
| Alibaba Qwen | [Model Studio Singapore Token Plan](providers/alibaba.toml) · Qwen4 Max, Qwen3.8 Max and Flash | [OpenRouter](models/openrouter/qwen-qwen4-max.toml), [Together AI](models/togetherai/qwen-qwen4-max.toml), [DeepInfra](models/deepinfra/qwen-qwen3.8-27b.toml), [Amazon Bedrock](models/amazon-bedrock/qwen.qwen3-coder-next.toml) |

The audit also added current Claude, GPT and Gemini models and selected
Gemma, DeepSeek, Mistral, Qwen and Nemotron models on
[OpenRouter](models/openrouter). DeepSeek V4.1 Flash was corroborated on
[Together AI](models/togetherai/deepseek-ai-deepseek-v4.1-flash.toml),
[Fireworks AI](models/fireworks-ai/accounts-fireworks-models-deepseek-v4p1-flash.toml)
and [DeepInfra](models/deepinfra/deepseek-ai-deepseek-v4.1-flash.toml).
The [OpenRouter model record](https://openrouter.ai/api/v1/model/openai/gpt-6.3-astra) and
[DeepInfra inventory](https://api.deepinfra.com/models/list) were read
without credentials. Together AI and Fireworks AI entries use their own
published serverless inventories and per-model IDs. Keep each
provider/model pair intact. For example, Anthropic names Fable
`claude-fable-5-2` and OpenRouter names it `anthropic/claude-fable-5.2`.
The serving endpoint, key, account eligibility, capabilities, billing and
data handling follow the selected route. A public inventory shows which
IDs a service advertises. Account access and the behavior of an upstream
deployment still require separate verification.

## Route qualification notes

| Area | What to verify before admission |
| --- | --- |
| OpenAI, xAI and Meta | Qualify Responses separately per provider, including stateless requests, tool continuation, event ordering and terminal usage. Retain OpenAI's existing default profile. Meta advertises Muse Wonder in preview. Confirm account eligibility and geographic availability. [xAI API](https://docs.grok.com/developers/rest-api-reference/inference) · [Meta API](https://dev.meta.ai/docs/overview) |
| Anthropic, MiniMax and Z.AI | Verify mandatory thinking, provider-specific effort settings, and stream and usage mapping. MiniMax uses the Messages route with a bearer key. Fable 5.2, MiniMax M4/M3.1 Flash and GLM-5.3 have documented restrictions on disabling thinking. [Fable](https://platform.claude.com/docs/en/models/fable-5-2/overview) · [MiniMax](https://platform.minimax.io/docs/api-reference/text-anthropic-api) · [GLM-5.3](https://docs.z.ai/guides/llm/glm-5.3) |
| SubQ | Qualify Savant 1.4 as a preview with a versioned ID. Chat fixes temperature at 1 and reasoning is mandatory. Snap 1.3 uses the Decisions API, which needs task-specific qualification. [SubQ models](https://docs.subq.ai/using-the-api/models/) |
| Alibaba and Tencent | The Alibaba draft targets a Singapore Token Plan key and endpoint. Qualify pay-as-you-go workspaces and other regions with their own endpoints and keys. Tencent targets the global-access Singapore site. Its key is site-specific. Check account access, approved serving geography and product terms. [Alibaba guide](https://www.alibabacloud.com/help/en/model-studio/qwen-code) · [Tencent TokenHub](https://cloud.tencent.com/document/product/1823/130079) |
| NVIDIA NIM | Qualify the hosted developer endpoint for rate limits, transient unavailability and tool and reasoning behavior. Keep deployment-specific quotas and pricing scoped to the selected route. [Hosted API considerations](https://docs.nvidia.com/aiq-blueprint/2.2.0-rc1/customization/swapping-models.html#nvidia-hosted-api-considerations) |
| Deployment-bound platforms | Microsoft Foundry needs the actual resource URL and deployment name. Google Cloud partner routes need a real project, location and credential, with publisher-specific operations for Claude and other models. Record these as operator-bound configurations during qualification. [Microsoft Foundry endpoints](https://learn.microsoft.com/en-us/azure/ai-foundry/model-inference/concepts/endpoints) · [Google Cloud partner-model endpoints](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/partner-models/use-partner-models) |
| Hosted platforms | Confirm the enabled upstreams, route-specific tools and parameters, privacy and fallback policy, and which endpoint supplied the result. Hosted alternatives are independently selected provider/model pairs. Require separate approval and meter evidence before a route may participate in workflow fallback. [Provider resolution](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/provider-and-model-resolution.md) |

The batch records source metadata and numerically precise limits where
transcribed. A missing limit or capability remains unknown. Spend
qualification requires dated rate evidence and separate route and meter
approval. Account and runtime qualification use the main project's
[protocol profiles](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/provider-protocol-profiles.md)
and the publisher's [contribution process](../docs/runbooks/contribute-catalog-data.md).
