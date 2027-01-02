# Direct and hosted model coverage

## Inventory refresh 2027-01-01

The [route audit](../docs/reference/model-coverage-2027-01-01.md) covers 242 deployments
from 20 providers. This review adds nine records, revises 22 existing ones and links
43 new evidence records to source hashes. Eight new routes enter the browser candidate.
Of 194 selections, 131 match signed setup 1/4. Another 63 are browser only, seven are
setup only and 41 are in neither selection. All ten archived routes remain excluded.

### Request settings and availability

- [Bedrock Kimi K3.2 Flash](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-moonshot-ai-kimi-k3-2-flash.html)
  always reasons. The default effort is `max`. Both inference profiles report automatic
  and explicit caching from 256 tokens. Explicit checkpoints require at least 30 minutes.
  The card gives a 1M context label without a separate numeric output ceiling.
- [Fireworks](https://docs.fireworks.ai/serverless/pricing) lists Kimi K3.2 Flash,
  HY4.1 Flash, Muse Spark Open and Nemotron 3.5 Super VL. Standard Muse Spark Open
  uses US capacity. The Ultra-fast preview has a separate router. The
  [media support table](https://docs.fireworks.ai/guides/video-audio-inputs.md)
  lists no audio input for MiniMax M3.1 Flash, M4 or GLM 5.3 Flash. Omit
  `audio_url` on these routes. The guide leaves audio support unconfirmed.
- OpenRouter [GLM 5.4 TEE](models/openrouter/z-ai-glm-5.4-tee.toml)
  requires reasoning and defaults to `max`. [HY4.1 Flash TEE](models/openrouter/tencent-hy4.1-flash-tee.toml)
  had one active endpoint on repeated checks after the previous outage.
  The draft DeepSeek V4 Pro output cap rose from 393,216 to 943,718.
  The [pricing review](pricing-observations.md#january-1-refresh) details the
  unresolved Gemma 4 31B quote. This route stays outside the browser.
- [Grok 5 Beta](https://docs.grok.com/developers/grok-5-beta) requires an invitation.
  Its 576,000-token shared window and 128,000-token default including reasoning and
  tool use apply to the beta only. Check the account and host before use.
- [Xiaomi](https://mimo.mi.com/docs/en-US/quick-start/usage-guide/text-generation/deep-thinking.md)
  demonstrates multiple tool calls in a MiMo V2.6 Pro response. On OpenRouter,
  the checker requires an active endpoint listing both tools and parallel calls.
  For MiMo V2.6 Flash, one of three endpoints did so on the final pass.

### Inventory checks

The four public feeds cover 98 curated records. The comparison checked 1,924 fields,
85 detail records and 67 OpenRouter endpoint lists with 504 active endpoints.
Six archived IDs remain absent and Ling 3.2 Flash still carries a retirement notice.
The selected subset passed all 1,086 field checks across 55 routes. Check the
[endpoint table](../docs/reference/model-coverage-2027-01-01.md#openrouter-endpoint-coverage)
before relying on a feature across routers.

The browser shows [request guidance](../docs/reference/model-coverage-2027-01-01.md#request-guidance)
for all 49 open questions about cache activation, reasoning and tools on 37 selected
routes. The **Exact context and output limits** filter matches 105 routes with both
numbers needed for a custom CLI text probe. Three selected routes have receipts for
a text stream and a completed tool call. Provider listings alone cannot establish
account access or successful generation.

| Provider source | Browser | All | Review |
|---|---:|---:|---|
| [Alibaba Cloud](https://www.alibabacloud.com/help/en/model-studio/token-plan-personal-overview) | 4 | 4 | All four Singapore Token Plan routes retain credit-based usage. |
| [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/models-api-compatibility.html) | 38 | 38 | Added Global and US profiles for Kimi K3.2 Flash from Oregon. Four legacy routes still require existing customer access. |
| [Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview) | 10 | 10 | Retained ten direct IDs. Access policies still apply to Opus 5.6 and the Fable family. |
| [DeepInfra](https://api.deepinfra.com/models/list) | 17 | 18 | No change to the 426 IDs. Ling 3.2 Flash is scheduled for withdrawal on January 4 and stays archived. |
| [DeepSeek](https://api-docs.deepseek.com/quick_start/pricing/) | 2 | 2 | Both direct models remain listed. Hosted variants have separate prices. |
| [EVREN](https://api.ssyz.org.tr/api/v1/public/llm-stats) | 4 | 6 | Four named chat models online across 14 entries. Two older IDs remain absent. |
| [Fireworks AI](https://docs.fireworks.ai/serverless/pricing) | 14 | 15 | Added four serverless Chat models. Reviewed the input matrix for three existing multimodal routes. |
| [Gemini](https://aistudio.google.com/docs/models) | 8 | 8 | Eight direct models. The January pricing for Flash 3.6 and 3.8 was already recorded. |
| [Meta](https://dev.meta.ai/docs/choose-a-model) | 6 | 6 | No additional direct Muse chat deployment found. Fireworks serves a separate Muse Spark Open route. |
| [MiniMax](https://platform.minimax.io/docs/guides/text-models-matrix) | 5 | 5 | Retained five direct routes. The Fireworks media matrix applies only to the hosted versions. |
| [Moonshot AI](https://platform.kimi.ai/docs/pricing/chat) | 4 | 4 | Four direct chat models. Cache controls for hosted Kimi K3.2 Flash differ by provider. |
| [NVIDIA NIM](https://integrate.api.nvidia.com/v1/models) | 3 | 4 | Three active curated IDs in the 33-entry directory. Retired Super 120B remains archived. |
| [OpenAI](https://developers.openai.com/api/docs/models/all) | 13 | 13 | Thirteen Responses IDs retained. No additional general chat model qualified. |
| [OpenRouter](https://openrouter.ai/api/v1/models) | 31 | 70 | 490 IDs in the list. Two additional TEE chat routes qualified. River 1 Base is a base model. |
| [SubQ](https://docs.subq.ai/using-the-api/models/) | 1 | 2 | Savant 1.4 shares one token budget. Savant 1.5 is in early access on the direct API. |
| [Tencent TokenHub](https://cloud.tencent.com/document/product/1823/130079) | 5 | 5 | Five Singapore IDs retained. The previous HY4 discount has ended. |
| [Together AI](https://docs.together.ai/docs/deprecations) | 15 | 17 | Revised the DeepSeek V4.1 Flash 1214 Spot rate. Two Qwen routes remain archived. |
| [xAI](https://docs.grok.com/developers/pricing) | 6 | 7 | Added Grok 5 Beta to the draft only. Six Responses models remain selected. |
| [Xiaomi MiMo](https://mimo.mi.com/docs/en-US/api/chat/openai-api-post) | 3 | 3 | The MiMo V2.6 Pro example shows parallel tool calls. General prefix activation conditions remain open. |
| [Z.ai](https://docs.z.ai/guides/overview/pricing) | 5 | 5 | No further direct chat ID or change to the reviewed unit rates found. |

## Inventory refresh 2026-12-29

The [route audit](../docs/reference/model-coverage-2026-12-29.md) covers 233 deployments across 20 providers.
The candidate adds 12 chat routes, updates 54 existing records and cites 85 new hashed captures.
Four older routes leave the selection. Of 186 browser entries, 131 match signed setup 1/4.
Another 55 appear only in the browser, seven only in setup and 40 only in the draft.
Ten archived routes stay outside the selection.

### Availability and controls

- [DeepInfra](https://deepinfra.com/inclusionAI/Ling-3.2-flash) still accepts Ling 3.2 requests
  and announces withdrawal on January 4, 2027. New selections use a separate
  [Ling 3.3](models/deepinfra/inclusionai-ling-3.3-flash.toml) entry. Thinking is on
  by default. Send `reasoning_effort="none"` for a direct answer.
  [SOV Omni 1 Mini](models/deepinfra/salesforce-sovereign-intelligence-sov-omni-1-mini.toml)
  accepts text and audio. It defaults to no reasoning and has no published cached rate.
- [EVREN](evren-qualification.md) lists Gemma 4 26B MoE. Gemma 4 31B and GLM-5.3
  dropped out. Stream and tool receipts stay on the exact archived profiles.
- Both OpenRouter lookups for `moonshotai/kimi-k3:tee` returned HTTP 404.
  [Tencent HY4.1 Flash TEE](https://openrouter.ai/api/v1/models/tencent/hy4.1-flash:tee/endpoints)
  reported one endpoint with status -5 on both checks. It stays out of selection.
  The standard HY4.1 Flash route remains separate.
- [Direct Kimi K3.2 Flash](models/moonshotai/kimi-k3.2-flash.toml) accepts five effort
  levels and defaults to max. Its 1,048,576-token output ceiling differs from
  [OpenRouter's 943,718](models/openrouter/moonshotai-kimi-k3.2-flash.toml).
  The [direct chat contract](https://platform.kimi.ai/docs/api/chat.md) rejects explicit
  cache breakpoints on K3. Choose 5 minutes or 1 hour for automatic writes.
- Seven new OpenRouter TEE routes cover DeepSeek V3.2, Muse Glimmer 1.5, Mistral Nemo,
  GPT OSS 120B, Qwen3 30B A3B Instruct 2507, Qwen3 Coder Next and Qwen3 VL 30B A3B Instruct.
  The [endpoint audit](../docs/reference/model-coverage-2026-12-29.md#openrouter-endpoint-coverage)
  records 504 active endpoints across 65 exact IDs. Thirty existing routes gained
  a parallel tool declaration. Coverage varies by endpoint.
- OpenRouter reduced the listed output ceilings for DeepSeek V4.1 Flash 1214 to
  393,216 and Kimi K3.1 Pro TEE to 65,535. The DeepSeek ceiling again matches setup 1/4.
  The [price review](pricing-observations.md#december-29-refresh) covers changes to rates.

The second inventory comparison checked 1,854 fields, 83 detail records and 65 endpoint lists.
The checker reports six missing draft IDs in `unlistedDrafts`. In `sunsettingDrafts`
it reports Ling 3.2 Flash after matching the archived date and successor against
the list and model detail. A selected deployment with the same warning fails review.
A follow-up found the same four inventories by ID. Endpoint counts can change during the day.
On 34 selected routes, [request guidance](../docs/reference/model-coverage-2026-12-29.md#request-guidance)
covers 46 unresolved questions about cache activation, reasoning or tools. Three selected
routes have a recorded text stream and tool round trip. Listing a route cannot establish
that the caller has access to it.

| Provider source | Browser | All | Review |
|---|---:|---:|---|
| [Alibaba Cloud](https://www.alibabacloud.com/help/en/model-studio/token-plan-personal-overview) | 4 | 4 | The four Singapore Token Plan IDs retain plan billing. The new speech and third-party entries have separate scopes. |
| [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/models-api-compatibility.html) | 36 | 36 | No changed price among the curated Oregon SKUs. Preview programs require separate eligibility. |
| [Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview) | 10 | 10 | All ten exact IDs remain listed. The retention policies on Opus 5.6 and the Fable family still apply. |
| [DeepInfra](https://api.deepinfra.com/models/list) | 17 | 18 | 426 IDs. Added Ling 3.3 Flash and SOV Omni 1 Mini. Held Ling 3.2 Flash. SOV Transcribe 1 is speech recognition. |
| [DeepSeek](https://api-docs.deepseek.com/quick_start/pricing/) | 2 | 2 | Both direct IDs remain listed. OpenRouter rates are separate. |
| [EVREN](https://api.ssyz.org.tr/api/v1/public/llm-stats) | 4 | 6 | Four named chat IDs online among 14 entries. Excluded the auto alias and the two missing IDs. |
| [Fireworks AI](https://docs.fireworks.ai/serverless/pricing) | 10 | 11 | GLM 5.4 gained Spot pricing. Serverless GPT OSS remains archived. |
| [Gemini](https://aistudio.google.com/docs/models) | 8 | 8 | All eight direct IDs retained. Flash 3.6 and 3.8 already include their January price schedules. |
| [Meta](https://dev.meta.ai/docs/choose-a-model) | 6 | 6 | No new direct Muse route identified. |
| [MiniMax](https://platform.minimax.io/docs/guides/text-models-matrix) | 5 | 5 | The international M4 Messages API now documents parallel tool control. The US endpoint differs. |
| [Moonshot AI](https://platform.kimi.ai/docs/pricing/chat) | 4 | 4 | Kimi K3.2 Flash launched. The chat API describes automatic prefix caching on all four K3 IDs. |
| [NVIDIA NIM](https://integrate.api.nvidia.com/v1/models) | 3 | 4 | Three current NIM IDs in the 33-entry directory. The older Super 120B remains absent. |
| [OpenAI](https://developers.openai.com/api/docs/models/all) | 13 | 13 | All thirteen Responses IDs retained. Separate restricted program access remains outside general selection. |
| [OpenRouter](https://openrouter.ai/api/v1/models) | 29 | 68 | 491 IDs. Eight new active chat routes, one new variant without an active endpoint and three archived IDs. |
| [SubQ](https://docs.subq.ai/using-the-api/models/) | 1 | 2 | Savant 1.4 keeps a shared output window. Direct 1.5 remains early access. The pricing page extends the discount. |
| [Tencent TokenHub](https://cloud.tencent.com/document/product/1823/130079) | 5 | 5 | No new direct Singapore chat ID confirmed. HY4 has a timed discount separate from list pricing. |
| [Together AI](https://docs.together.ai/docs/deprecations) | 15 | 17 | The two archived Qwen offerings are still unavailable. The [Kimi K3.2 Flash card](https://www.together.ai/models/kimi-k3-2-flash) still says coming soon. |
| [xAI](https://docs.grok.com/developers/pricing) | 6 | 6 | Six Responses routes. The default visible answer budget does not establish an output ceiling. |
| [Xiaomi MiMo](https://mimo.mi.com/docs/en-US/api/chat/openai-api-post) | 3 | 3 | Prefix reuse remains documented. The public API provides no general activation rule for these three IDs. |
| [Z.ai](https://docs.z.ai/guides/overview/pricing) | 5 | 5 | No change found in the direct token prices. Plan allowances have separate terms. |

## Inventory refresh 2026-12-25

The [route audit](../docs/reference/model-coverage-2026-12-25.md) covers 221 deployments from 20 providers.
This review adds eight chat routes, updates 32 existing records and includes
63 new hashed captures. The review date uses Istanbul time. The captures
use UTC on December 24. The browser candidate contains 178 routes, of
which 134 also appear in signed setup 1/4. The remaining 44 browser routes,
four setup-only routes and 39 draft-only routes require separate treatment.
All six archived records stay outside the browser.

### New chat routes

- [Particle-1 free](models/openrouter/particle-ai-particle-1-free.toml)
  shares OpenRouter's [free request limits](https://openrouter.ai/docs/api/reference/limits).
  The current endpoint reports no implicit cache flag. The exact model feed
  reports 943,718 output tokens. [HY4.1 Flash](models/openrouter/tencent-hy4.1-flash.toml)
  defaults to high effort and lists 65,536 output tokens.
- [HY4.1 Flash on DeepInfra](models/deepinfra/tencent-hy4.1-flash.toml) answers
  directly by default. Its documented high effort option and 131,072 output
  cap apply to this ID. [GLM-5.4](models/deepinfra/zai-org-glm-5.4.toml)
  requires thinking and defaults to maximum effort within a 1,000,000-token window.
- The Fireworks portal reports ready serverless chat, function calling,
  image input and a 1,048,576-token window for [GLM-5.4](models/fireworks-ai/accounts-fireworks-models-glm-5p4.toml),
  [GLM-5.3 Flash](models/fireworks-ai/accounts-fireworks-models-glm-5p3-flash.toml),
  [DeepSeek V4.1 Flash 1017](models/fireworks-ai/accounts-fireworks-models-deepseek-v4p1-flash-1017.toml)
  and [Inkling 2 Small](models/fireworks-ai/accounts-fireworks-models-inkling-2-small.toml).
  The [GLM-5.3 Flash example](https://docs.fireworks.ai/serverless/specialized-model-inference/overview.md)
  recommends low effort to avoid spending a short response budget on reasoning.
  Fireworks provides no equivalent effort mapping for GLM-5.4 or Inkling 2 Small.
  The portal's sample output budget is an example. Input and output share a window.

### Inventory and availability

Two passes checked OpenRouter, DeepInfra, EVREN and NVIDIA. The second
matched 1,720 field comparisons, 74 model details and 58 OpenRouter
endpoint lists. The [endpoint table](../docs/reference/model-coverage-2026-12-25.md#openrouter-endpoint-coverage)
covers 490 active endpoints. GLM-5.4 dropped from 21 to 20 during review.
Two report parallel tool calls. For Qwen4 35B A3B, 16 of 18 report implicit caching.
The top provider output ceilings fell from 393,216 to 65,536 for
[DeepSeek V4.1 Flash 1214 TEE](models/openrouter/deepseek-deepseek-v4.1-flash-1214-tee.toml)
and from 943,718 to 524,288 for [MiniMax M4](models/openrouter/minimax-minimax-m4.toml).

OpenRouter added six IDs and removed five. None of the removals matched
a curated deployment. Three additions target batch processing, covering
Opus 5.6, Sonnet 5.6 and Gemini Nano Banana 3. [Toolcall Fast](https://openrouter.ai/scaledown/toolcall-fast)
returns a tool call only. These four IDs stay outside interactive chat.
The [price review](pricing-observations.md#december-25-refresh) separates
list prices, promotions and service tiers.

| Provider source | Browser | All | Review |
|---|---:|---:|---|
| [Alibaba Cloud](https://www.alibabacloud.com/help/en/model-studio/token-plan-personal-overview) | 4 | 4 | Four Singapore Token Plan routes remain scoped to plan credits and interactive use. |
| [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/models-api-compatibility.html) | 36 | 36 | No new eligible Oregon deployment or changed in-scope SKU. EU and restricted program listings require separate access. |
| [Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview) | 10 | 10 | Ten direct records remain listed. Keep retention requirements on Opus 5.6 and the Fable family. |
| [DeepInfra](https://api.deepinfra.com/models/list) | 16 | 16 | 425 listed IDs. Both new chat IDs have model-specific API schemas and documented effort settings. |
| [DeepSeek](https://api-docs.deepseek.com/quick_start/pricing/) | 2 | 2 | Both direct IDs remain available in the inventory. The routed price changes are separate. |
| [EVREN](https://api.ssyz.org.tr/api/v1/public/llm-stats) | 5 | 5 | Five matching services in the 15-ID inventory. The peak flag changed with the time window. |
| [Fireworks AI](https://docs.fireworks.ai/serverless/pricing) | 10 | 11 | Four more serverless chat IDs. GPT OSS remains outside the selection. The Qwen3.8 27B portal requires dedicated serving. |
| [Gemini](https://aistudio.google.com/docs/models) | 8 | 8 | Eight direct IDs retained. Helium uses a shared token window. |
| [Meta](https://dev.meta.ai/docs/choose-a-model) | 6 | 6 | No change found in the six direct Muse offerings. |
| [MiniMax](https://platform.minimax.io/docs/guides/text-models-matrix) | 5 | 5 | Keep the direct Messages limits. The new M4 output ceiling applies to OpenRouter. |
| [Moonshot AI](https://platform.kimi.ai/docs/pricing/chat) | 3 | 3 | Kimi K3.2 Flash still requires a sales contact. No new generally available direct ID confirmed. |
| [NVIDIA NIM](https://integrate.api.nvidia.com/v1/models) | 3 | 4 | Three of four draft IDs appear among 33 listed models. The archived Super 120B remains absent. |
| [OpenAI](https://developers.openai.com/api/docs/models/all) | 13 | 13 | Thirteen Responses models retained. A restricted program listing does not establish general access. |
| [OpenRouter](https://openrouter.ai/api/v1/models) | 22 | 60 | 489 listed IDs. Two additions for interactive chat. Two archived routes remain unlisted. |
| [SubQ](https://docs.subq.ai/using-the-api/models/) | 1 | 2 | The direct 1.5 route requires early access. Snap is a decision model. Savant 1.4 retains a shared output budget. |
| [Tencent TokenHub](https://cloud.tencent.com/document/product/1823/130079) | 5 | 5 | No new direct Singapore route confirmed for HY4.1 Flash. Keep the hosted IDs distinct. |
| [Together AI](https://docs.together.ai/docs/deprecations) | 15 | 17 | Two Qwen IDs remain unavailable. Kimi K3.2 Flash is still marked as coming soon. |
| [xAI](https://docs.grok.com/developers/pricing) | 6 | 6 | Six Responses routes retain a default visible answer budget. A hard output limit remains open. |
| [Xiaomi MiMo](https://mimo.mi.com/docs/en-US/api/chat/openai-api-post) | 3 | 3 | Three routes have prefix reuse evidence. The API reference gives no explicit cache switch. |
| [Z.ai](https://docs.z.ai/guides/overview/pricing) | 5 | 5 | No change to the direct token rates. A coding plan quota promotion has separate terms. |

The [request notes](../docs/reference/model-coverage-2026-12-25.md#request-guidance)
cover 45 open questions on 33 selected routes. Each note gives a source and
an action for the caller. Provider declarations alone cannot establish account
access, visible streaming or a tool round trip. Five exact profiles have visible
stream evidence and four have tool proofs. Signed setup and connections remain unchanged.

## Inventory refresh 2026-12-22 PM

The [afternoon audit](../docs/reference/model-coverage-2026-12-22-pm.md)
covers 213 deployments across 20 providers. It adds seven routes, revises
30 existing records and links 47 new evidence records to captured source
hashes. The browser candidate includes 170 routes. Compared with signed
setup 1/4, 134 are shared, 36 are browser-only and four are setup-only.
Another 39 are draft-only. Six archived deployments stay out of the browser.
The [price review](pricing-observations.md#december-22-afternoon-refresh)
covers all 19 new observations.

### Additions and access

- [Alibaba Cloud](https://www.alibabacloud.com/help/en/model-studio/qwen-code)
  added [Qwen4 35B A3B](models/alibaba/qwen4-35b-a3b.toml) to the Singapore
  Token Plan for Personal and Team customers. The [model card](https://www.alibabacloud.com/help/en/model-studio/qwen4-35b-a3b)
  gives a 1,000,000-token window and output labels of 256K with thinking or
  128K without it. The [Chat Completions reference](https://www.alibabacloud.com/help/en/model-studio/qwen-api-via-openai-chat-completions)
  gives Qwen4 Max and 35B A3B explicit cache durations of five minutes
  (default) or one hour. Qwen3.8 Max and Flash default to xhigh with a
  131,072-token budget. The [plan FAQ](https://www.alibabacloud.com/help/en/model-studio/token-plan-faq)
  sets a minimum budget of one token. Choose either effort or budget in each request.
- Bedrock Runtime in Oregon lists US and Global cross-Region profiles for
  [GPT-6.1 Terra](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-1-terra.md),
  [GPT-6.2 Sol](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-2-sol.md)
  and [GPT-6.2 Astra](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-2-astra.md).
  All six use Responses, a 1,050,000-token window, a 128,000-token output
  cap and 30-minute caching from 1,024 tokens. AWS forwards reasoning effort.
  The catalog leaves the provider-specific list of values open. Ten Responses
  profiles now call out the non-streaming requirement for JSON Schema.
- Bedrock [Kimi K3](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-moonshot-ai-kimi-k3.md)
  and [GLM 5.3](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-zai-glm-5-3.md)
  entered Legacy on December 16 and retire on January 30, 2027.
  [AWS lifecycle rules](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle.html)
  restrict new adoption. Devstral 2 and Qwen3 Coder 480B have the same
  restriction until retirement on March 30, 2027. GLM 5.4 needs an eligible
  account. The Kimi and GLM profiles specify a 30-minute retention minimum.
  An application cannot infer a selectable duration from this guarantee.

### Inventory cross-check

Two passes compared [OpenRouter](https://openrouter.ai/api/v1/models) (488 IDs),
[DeepInfra](https://api.deepinfra.com/models/list) (423), [EVREN](https://api.ssyz.org.tr/api/v1/public/llm-stats)
(15) and [NVIDIA](https://integrate.api.nvidia.com/v1/models) (33) with the
morning captures. No listing IDs changed. The [endpoint table](../docs/reference/model-coverage-2026-12-22-pm.md#openrouter-endpoint-coverage)
records 463 active endpoints across 56 OpenRouter routes in the final pass.
Eleven inventories were refreshed. Three returned to their morning counts.
All 17 endpoints for Qwen4 35B A3B list tools, one lists parallel tools and
15 report implicit caching. The final pass matched 1,620 field checks,
70 model details and 56 endpoint lists. Three previously unlisted draft IDs
remain absent. Endpoint counts can change between requests.

The [morning source table](#provider-review) identifies the other provider
portals. The refresh found no further eligible additions on those routes.
[Kimi K3.2 Flash on Together](https://www.together.ai/models/kimi-k3-2-flash)
was still marked as coming soon. [Direct Kimi terms](https://platform.kimi.ai/docs/pricing/chat)
require contacting sales. Neither establishes an available general endpoint.
Xiaomi now has explicit notes on its temporary cache write offer.

Twelve browser rows describe [account requirements](../docs/reference/model-coverage-2026-12-22-pm.md#access-requirements).
[Request guidance](../docs/reference/model-coverage-2026-12-22-pm.md#request-guidance)
covers every open cache, reasoning or tool question in the browser candidate.
The five exact text stream records and four tool round trips are unchanged.
The signed setup, provider connections and runtime price table remain unchanged.

## Inventory refresh 2026-12-22

The [deployment audit](../docs/reference/model-coverage-2026-12-22.md)
covers 206 model and route combinations across 20 providers. This review
adds ten, updates 29 existing records and records 61 new source hashes.
Nine additions enter the 163-route browser candidate. Direct SubQ Savant
1.5 stays in the draft pending early access. The [price review](pricing-observations.md#december-22-inventory-refresh)
covers the new offers, cache write durations and time-limited discounts.

### Provider review

The counts include drafts and archives. Each link points to a provider
source for the check. A listing confirms what the service advertises at
the time of capture. Access still depends on the account, region and route.

| Source | Routes | Result for this catalog |
|---|---:|---|
| [Alibaba Cloud](https://www.alibabacloud.com/help/en/model-studio/token-plan-personal-overview) | 3 | Retain the Singapore Token Plan scope, credits and interactive-use limits. |
| [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/models-api-compatibility.html) | 30 | Add Opus and Sonnet 5.6 on US cross-Region Messages from Oregon. Include retention requirements for Opus 5.6 and Fable 5.2. |
| [Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview) | 10 | Add Opus and Sonnet 5.6. Match all ten active IDs to individual API records and the model table. |
| [DeepInfra](https://api.deepinfra.com/models/list) | 14 | 423 listed IDs, unchanged. All 14 chat records matched their individual cards. |
| [DeepSeek](https://api-docs.deepseek.com/quick_start/pricing/) | 2 | Both direct IDs remain listed. No change to direct tariffs. |
| [EVREN](https://api.ssyz.org.tr/api/v1/public/llm-stats) | 5 | 15 IDs, five selected services online. The current peak indicator changed within the same tariff schedule. |
| [Fireworks AI](https://docs.fireworks.ai/serverless/pricing) | 7 | No additional eligible serverless route found. The archived GPT OSS service remains excluded. |
| [Gemini](https://aistudio.google.com/docs/models) | 8 | Retain the eight exact API IDs. The [Helium guide](https://aistudio.google.com/docs/whats-new-gemini-helium) clarifies video processing defaults. |
| [Meta](https://dev.meta.ai/docs/choose-a-model) | 6 | No change identified to the selected Muse models and settings. |
| [MiniMax](https://platform.minimax.io/docs/guides/text-models-matrix) | 5 | Preserve direct Messages limits. The M4 ceiling change below applies to OpenRouter. |
| [Moonshot AI](https://platform.kimi.ai/docs/pricing/chat) | 3 | Keep direct rates separate from the new TEE offer on OpenRouter. |
| [NVIDIA NIM](https://integrate.api.nvidia.com/v1/models) | 4 | 33 IDs, three hosted catalog matches. Archived Super 120B is still absent. |
| [OpenAI](https://developers.openai.com/api/docs/models/all) | 13 | Retain 13 Responses models. Restricted-program and pricing-only entries have no confirmed general route. |
| [OpenRouter](https://openrouter.ai/api/v1/models) | 58 | 480 to 488 IDs. Five exact additions, 56 active matches and two absent archived IDs. |
| [SubQ](https://docs.subq.ai/using-the-api/models/) | 2 | Update Savant 1.4 pricing. Record Savant 1.5 separately with early-access terms. |
| [Tencent TokenHub](https://cloud.tencent.com/document/product/1823/130079) | 5 | No new model-specific cache activation settings found for the three open cases. |
| [Together AI](https://docs.together.ai/docs/deprecations) | 17 | Retirement of two Qwen models moved to January 4, 2027. Their cards still rule out serverless use. |
| [xAI](https://docs.grok.com/developers/pricing) | 6 | Keep direct Responses pricing separate from Grok Build. |
| [Xiaomi MiMo](https://mimo.mi.com/docs/en-US/api/chat/openai-api-post) | 3 | Retain direct API records. No additional model-specific cache controls found. |
| [Z.ai](https://docs.z.ai/guides/overview/pricing) | 5 | No changes identified to the direct routes. The GLM 5.3 TEE listing belongs to OpenRouter. |

### Routing and account checks

OpenRouter added [Opus 5.6](https://openrouter.ai/api/v1/model/anthropic/claude-opus-5.6),
[Sonnet 5.6](https://openrouter.ai/api/v1/model/anthropic/claude-sonnet-5.6),
[Kimi K3.1 Pro TEE](https://openrouter.ai/api/v1/model/moonshotai/kimi-k3.1-pro:tee),
[GLM 5.3 TEE](https://openrouter.ai/api/v1/model/z-ai/glm-5.3:tee) and
[Savant 1.5](https://openrouter.ai/api/v1/model/subquadratic/subq-savant-1.5).
The two moving TEE aliases remain excluded. The [GPT-6.2 Cyber endpoint list](https://openrouter.ai/api/v1/models/openai/gpt-6.2-cyber/endpoints)
had no active endpoint. A model ID alone cannot qualify it for selection.

Twelve existing inventories changed. The [endpoint table](../docs/reference/model-coverage-2026-12-22.md#openrouter-endpoint-coverage)
covers 463 active endpoints. Of 17 endpoints serving Qwen4 35B A3B, 15
reported implicit caching. The maximum output for [MiniMax M4](https://openrouter.ai/api/v1/model/minimax/minimax-m4)
rose from 524,288 to 943,718 tokens in the draft. The
[MiMo V2.6 Flash listing](https://openrouter.ai/api/v1/model/xiaomi/mimo-v2.6-flash)
dropped `logprobs` and `top_logprobs`. Both are outside the current schema.

Use the [inventory check](#reproduce-the-inventory-checks) with the two
consecutive capture sets. The four feeds above produced no mismatches across
1,620 field checks, 70 model details and 56 endpoint inventories. Three
unlisted draft IDs are tracked separately. Serverless cards for
[Qwen4 Max](https://www.together.ai/models/qwen4-max) and
[Qwen3.8 Flash](https://www.together.ai/models/qwen3-8-flash) override
any inference about availability from the revised retirement date.

Six archived deployments remain outside the browser. Six selected routes
display [account requirements](../docs/reference/model-coverage-2026-12-22.md#access-requirements).
Signed setup 1/4 still has 138 routes and shares 134 with this selection.
There are five exact visible text stream records and four completed tool
round trips. The [remaining questions](../docs/reference/model-coverage-2026-12-22.md#gaps-by-provider)
include 42 request settings across 30 selected routes. The browser shows
source-linked guidance on what to omit until the service confirms support.

## Inventory refresh 2026-12-21

The [deployment audit](../docs/reference/model-coverage-2026-12-21.md) covers
196 routes across 20 providers. This review adds one route, revises 21 existing
records and includes 25 new evidence records. The public candidate has 154 routes.
The [price review](pricing-observations.md#december-21-inventory-refresh)
includes a change from free access to paid usage on SubQ Savant 1.4.

### Inventory and routing

| Provider | Prior IDs | Current IDs | Result for catalog records |
|---|---:|---:|---|
| [OpenRouter](https://openrouter.ai/api/v1/models) | 479 | 480 | One new TEE variant. 51 exact matches, two archived IDs absent. |
| [DeepInfra](https://api.deepinfra.com/models/list) | 423 | 423 | All 14 records have a public chat schema and a matching individual model card. |
| [EVREN](https://api.ssyz.org.tr/api/v1/public/llm-stats) | 15 | 15 | All five selected models reported online. The current peak indicator changed on Monday. The tariff schedule stayed the same. |
| [NVIDIA](https://integrate.api.nvidia.com/v1/models) | 33 | 33 | All three selected NIM IDs remain listed. The archived Super 120B endpoint remains absent. |

The new [Inkling 2 Small TEE](https://openrouter.ai/thinkingmachines/inkling-2-small:tee)
accepts text and images. Its [model response](https://openrouter.ai/api/v1/model/thinkingmachines/inkling-2-small:tee)
specifies 524,288 context tokens and 471,859 maximum output tokens.
Reasoning is mandatory and defaults to high. Other settings are minimal,
low, medium and max. The [Tinfoil endpoint](https://openrouter.ai/api/v1/models/thinkingmachines/inkling-2-small:tee/endpoints)
reported tools, structured output and implicit caching. The provider listing
does not establish a working stream on a particular account.

Ten existing OpenRouter endpoint inventories changed. The
[endpoint table](../docs/reference/model-coverage-2026-12-21.md#openrouter-endpoint-coverage)
counts 445 active endpoints across 51 routes. For example, DeepSeek V4.1 Flash
1214 gained three parallel tool declarations while the smallest reported
window fell to 250,000 tokens. Muse Glimmer 1.5 now has three endpoints,
with implicit caching on all three. In the draft, the top-provider maximum
output rose from 693,000 to 943,718 on [Kimi K3.1 Pro](https://openrouter.ai/api/v1/model/moonshotai/kimi-k3.1-pro)
and from 65,536 to 235,929 on [Nemotron 3.5 Lightning](https://openrouter.ai/api/v1/model/nvidia/nemotron-3.5-lightning).
Both remain outside the public selection.

### Model cards and client access

- The three Singapore Token Plan routes now link to the [interactive use
  rules](https://www.alibabacloud.com/help/en/model-studio/token-plan-permissions-and-usage).
  Alibaba excludes automated scripts, backend integrations and unattended batches.
- The [DeepSeek V4.1 Flash](https://deepinfra.com/deepseek-ai/DeepSeek-V4.1-Flash)
  card lists images and text. [Ling 3.2 Flash](https://deepinfra.com/inclusionAI/Ling-3.2-flash)
  and [Nemotron 3.5 Super VL](https://deepinfra.com/nvidia/NVIDIA-Nemotron-3.5-Super-VL)
  also accept video. The review uses the model input lists and individual
  DeepInfra tags. The shared chat schema accepts additional content types
  for other models.
- The [Fireworks Qwen4 35B A3B card](https://fireworks.ai/models/fireworks/qwen4-35b-a3b)
  rules out serverless inference. Its [training listing](https://docs.fireworks.ai/fine-tuning/training-api/serverless)
  does not qualify it for this catalog's shared chat endpoint.
- Six archived routes remain outside the selection. The
  [Together deprecations](https://docs.together.ai/docs/deprecations) and
  two unlisted OpenRouter variants still account for four differences
  from the signed selection. The other two were already outside setup.
- Signed setup 1/4 still contains 138 routes. It shares 134 with this
  candidate. The browser adds 20 and omits four. There are five exact
  stream records and four tool round trips. The existing account, rate
  and client qualification requirements still apply.

### Reproduce the inventory checks

Store each raw HTTPS response under the lowercase SHA-256 of its exact URL.
The four list URLs are in the table above. For each listed catalog model
also save the matching `https://api.deepinfra.com/models/{id}` or
`https://openrouter.ai/api/v1/model/{id}`. Save OpenRouter routing data from
`https://openrouter.ai/api/v1/models/{id}/endpoints`. Preserve slashes,
case and variant suffixes. The previous directory only needs list captures.

```sh
python3.11 -B scripts/check_public_inventory.py curation "$captures" \
  --details "$captures" --endpoints "$captures" --include-nvidia \
  --include-drafts --previous "$previous"
```

The comparison found no mismatches across 1,498 field checks, 65 individual
model comparisons and 51 endpoint inventories. It also checked NVIDIA IDs.
Three unlisted draft IDs appear separately. These checks use saved responses
and cannot verify credentials, quota or inference.

## Inventory refresh 2026-12-20

The [deployment audit](../docs/reference/model-coverage-2026-12-20.md)
covers 195 routes across 20 providers. The browser candidate includes 153.
This review adds five chat routes and updates 124 existing records. Each of
the 122 new evidence records includes a source hash and UTC timestamp.
The review date follows Istanbul time.

| Serving API | Exact model ID | Reasoning and routing |
|---|---|---|
| [DeepInfra](https://deepinfra.com/meta-models/Muse-Glimmer-1.5-30B) | `meta-models/Muse-Glimmer-1.5-30B` | Default xhigh. The 1,048,576-token context does not establish a standalone Chat Completions output cap. |
| [OpenRouter](https://openrouter.ai/api/v1/model/meta/muse-glimmer-1.5) | `meta/muse-glimmer-1.5` | Mandatory reasoning, default medium. Both active endpoints reported automatic caching. |
| [OpenRouter](https://openrouter.ai/api/v1/model/moonshotai/kimi-k3:tee) | `moonshotai/kimi-k3:tee` | Separate TEE route, default max. The provider lists none as an option. |
| [OpenRouter](https://openrouter.ai/api/v1/model/prime-intellect/intellect-4) | `prime-intellect/intellect-4` | Text only. Mandatory reasoning defaults to max. The endpoint reported implicit caching. |
| [OpenRouter](https://openrouter.ai/api/v1/model/prime-intellect/intellect-4:free) | `prime-intellect/intellect-4:free` | Same effort levels. Its endpoint reported no implicit caching. [Free request limits](https://openrouter.ai/docs/api/reference/limits) apply. |

### Listing changes

The [OpenRouter listing](https://openrouter.ai/api/v1/models) grew from
475 to 479 IDs. Seven appeared. The two asynchronous batch variants and
the moving Kimi TEE alias stay outside the fixed chat selection. The
three removed GLM IDs were outside curation. The [DeepInfra list](https://api.deepinfra.com/models/list)
grew from 422 to 423. EVREN and NVIDIA retained their respective 15 and 33 IDs.
Two absent OpenRouter IDs and the retired Together Qwen pair remain outside
the browser. Their identities and historical observations stay in the draft.

The [offline comparison](#inventory-refresh-2026-12-18) matched 69 exact
deployments and completed 1,474 field checks across OpenRouter, DeepInfra
and EVREN. The [endpoint table](../docs/reference/model-coverage-2026-12-20.md#openrouter-endpoint-coverage)
covers 454 active endpoints on 50 listed OpenRouter routes. Endpoint status
is a snapshot. An account may have different access, quotas and routing.

For [Qwen4 35B A3B](https://openrouter.ai/api/v1/models/qwen/qwen4-35b-a3b/endpoints),
17 of 18 active endpoints reported tools, one also reported parallel calls
and 16 reported implicit caching. Context windows ranged from 262,144 to
1,048,576 tokens. The [top provider](https://openrouter.ai/api/v1/model/qwen/qwen4-35b-a3b)
listed 500,000. One of ten DeepSeek V4 Pro endpoints reported parallel calls.
Gemma 4 31B now has 17 of 23 reporting automatic caching. The latter two
models remain draft only. See the [price review](pricing-observations.md#december-20-inventory-refresh).

### Other provider updates

The direct Google pages for [Carbon](https://aistudio.google.com/docs/models/gemini-4-carbon),
[Hydrogen](https://aistudio.google.com/docs/models/gemini-4-hydrogen) and
[Neon](https://aistudio.google.com/docs/models/gemini-4-neon) shorten their
display names. The three API IDs retain `gemini-4-`. The synchronous route
keeps its 65,536-token limit. [Long decode](https://aistudio.google.com/docs/long-decode)
can require additional requests.

Eleven Together AI cards supplied 26 missing input declarations.
[MiniMax M3.1 Flash](https://www.together.ai/models/minimax-m3-1-flash)
documents five effort values alongside the [hybrid toggle](https://docs.together.ai/docs/inference/chat/reasoning).
The [Together deployment guide](https://dev.meta.ai/docs/muse-glimmer/deploy)
specifies 32,768 output tokens per request on `meta-models/Muse-Glimmer-30B`.
It describes reasoning output without a documented selector on this route.

### Follow-up on missing fields

This pass updated 38 routes with 21 supporting records. It added 11 audio
and nine video declarations, ten parallel tool declarations, six structured
output declarations and 14 shared output constraints. The [route audit](../docs/reference/model-coverage-2026-12-20.md#coverage)
tracks the remaining gaps across both the selection and the full draft.

- [DeepInfra Chat Completions](https://docs.deepinfra.com/api-reference/chat-completions/openai-chat-completions.md),
  [Meta Responses](https://dev.meta.ai/docs/api-reference/responses/schemas.md)
  and [Fireworks Chat Completions](https://docs.fireworks.ai/api-reference/post-chatcompletions.md)
  document shared context limits. DeepInfra caps generation at the smaller
  of 65,536 tokens and the remaining context when the caller explicitly sends
  `max_tokens: null`. Omitting the parameter can give a different result.
- [xAI Responses](https://docs.grok.com/developers/rest-api-reference/inference/responses.md)
  defaults to 128,000 visible output tokens on the six direct routes.
  Reasoning and function calls fall outside that budget. The caller can ask
  for more tokens. The maximum remains open.
- [Fireworks JSON schema mode](https://docs.fireworks.ai/structured-responses/structured-response-formatting.md)
  suppresses reasoning output. [Fireworks video input](https://docs.fireworks.ai/guides/video-audio-inputs.md)
  supports MiniMax M3.1 Flash on serverless. It remains disabled for M4.
- [SubQ Chat Completions](https://docs.subq.ai/endpoints/chat-completions-api/)
  excludes audio and video. [Z.ai GLM-5.3](https://docs.z.ai/guides/llm/glm-5.3)
  accepts text only. The [Flash variants](https://docs.z.ai/guides/vlm/glm-5.3-flash)
  and [GLM-5.4](https://docs.z.ai/guides/llm/glm-5.4) accept video.
  Inputs on [DeepInfra Kimi K3.1 Pro](https://deepinfra.com/moonshotai/Kimi-K3.1-Pro)
  and [Flash 1214](https://deepinfra.com/deepseek-ai/DeepSeek-V4.1-Flash-1214)
  follow their own modality lists.
- Parallel tool calls are documented for Meta Responses,
  [SubQ Savant](https://docs.subq.ai/using-the-api/function-calling/),
  [DeepSeek Flash](https://api-docs.deepseek.com/updates/) and
  [Qwen3.8 Max and Flash](https://www.alibabacloud.com/help/en/model-studio/qwen-function-calling).
  These declarations leave live tool round trips open.
- The [Xiaomi image example](https://mimo.mi.com/docs/en-US/quick-start/usage-guide/multimodal-understanding/image-understanding.md)
  records a prefix hit without an explicit cache setting for MiMo V2.6 Pro.
  The other MiMo variants retain their own published evidence.

### Model portals and request parameters

The portal review updated 44 records and added 27 source captures. It
covered all 34 selected routes flagged in the previous pass, four
additional OpenRouter cache reports and six archived routes.

- Qwen documents [Coder Next](https://huggingface.co/Qwen/Qwen3-Coder-Next)
  and [Coder 480B A35B Instruct](https://huggingface.co/Qwen/Qwen3-Coder-480B-A35B-Instruct)
  as non-thinking models. Both Bedrock records exclude reasoning controls.
- The [Fireworks MiniMax M3.1 Flash card](https://fireworks.ai/models/fireworks/minimax-m3p1-flash/)
  now describes adjustable effort from low to max with thinking always on.
  Only the two published endpoints of the range are recorded. The
  [Together Kimi K3.1 Pro example](https://www.together.ai/blog/kimi-k3-1-pro-api)
  states that reasoning starts enabled and counts toward output billing.
  Its adjustable settings remain open.
- NVIDIA's hosted schemas for [Ultra](https://build.nvidia.com/nvidia/nemotron-3-ultra-550b-a55b/apireference.md)
  and [Lightning](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/apireference.md)
  reject undeclared request fields. Neither accepts `tools`,
  `parallel_tool_calls` or `response_format`. The [Super VL schema](https://build.nvidia.com/nvidia/nemotron-3.5-super-vl-120b-a12b/apireference.md)
  includes all three fields. This distinction applies to the hosted API.
- The [billing review](pricing-observations.md#december-20-inventory-refresh)
  covers the three Token Plan and three developer endpoints without unit prices.
  The [request notes](../docs/reference/model-coverage-2026-12-20.md#request-guidance)
  cite the source for each open control. A note never enables a feature.
- Six archived offers require a fresh availability review before selection.
  The two missing OpenRouter IDs have empty endpoint arrays. Together
  lists two Qwen removals. NVIDIA deprecated the free Super 120B endpoint
  and Fireworks excludes GPT OSS 120B from serverless inference.

Signed setup 1/4 remains at 138 routes. The browser candidate differs on
110 retained routes, adds 19 and omits four. Five profiles have recorded
visible streams and four have tool round trips. The five new IDs have
provider evidence only. The reviewed endpoint counts never enable tools
or streaming in the client.

## Inventory refresh 2026-12-18

The [deployment audit](../docs/reference/model-coverage-2026-12-18.md)
lists the selection, stream and tool proofs, cache, reasoning, limits,
prices and remaining gaps for each of 190 deployments. This follow-up
changed 54 existing model files and added six chat routes with 38 new evidence
records in total. The browser candidate has 148 routes across 20 providers.
The earlier reviews below preserve their original counts.

| Provider | Added model IDs | Conditions |
|---|---|---|
| [Gemini](https://aistudio.google.com/docs/models/gemini-helium) | `gemini-helium` | Thinking defaults to high. The default 65,536 output tokens share a 1,048,576-token window with input and thinking. |
| [OpenRouter](https://openrouter.ai/api/v1/models) | `google/gemini-helium`, `deepseek/deepseek-v4.1-flash-1214:tee`, `nex-agi/nex-ic` | The routed Helium entry reports medium effort and a 65,536-token output maximum. The TEE ID has a separate price. |
| [Fireworks AI](https://fireworks.ai/models/fireworks/minimax-m3p1-flash) | `accounts/fireworks/models/minimax-m3p1-flash` | Thinking is always on. The card gives no adjustable effort levels. |
| [Together AI](https://docs.together.ai/docs/serverless/models) | `deepseek-ai/DeepSeek-V4.1-Flash-1214-fast` | Fast, Standard and Spot have separate IDs. Keep their controls and rates separate. |

The OpenRouter comparison found five additions and three removals in
the full listing. The other additions are a moving alias and a batch
variant. None of the three removals belonged to the curated set.
Previously unlisted `meta/muse-ember-1.1:free` and `qwen/qwen3.8-flash-next`
remain outside the browser. The published DeepInfra and EVREN ID sets
did not change. The 64 matched routes across these three providers passed
1,373 field comparisons, including a check of both daily price windows.
All 46 listed OpenRouter routes had at least one active endpoint.

For the [Qwen4 35B A3B](https://openrouter.ai/api/v1/models/qwen/qwen4-35b-a3b/endpoints)
and [Gemma 4 31B](https://openrouter.ai/api/v1/models/google/gemma-4-31b-it/endpoints)
routes, 16 of 18 and 18 of 24 active endpoints respectively reported
implicit caching. No model-wide guarantee follows. [MiMo](https://mimo.mi.com/docs/en-US/price/pay-as-you-go.md)
documents prefix hits for three models but leaves activation open.
Six direct [Gemini](https://aistudio.google.com/docs/caching) entries now
record the 4,096-token minimum. Use the exact route's evidence for
input modalities, reasoning defaults and [price changes](pricing-observations.md#december-18-inventory-refresh).

Reproduce the offline listing comparison with the
[saved responses](#provider-review-2026-12-15) for both dates. The command
separates changes to the full listing from mismatches in curated records
and reports missing held IDs under `unlistedDrafts`.

```sh
python3.11 -B scripts/check_public_inventory.py curation "$captures" \
  --endpoints "$captures" --include-drafts --previous "$previous"
```

The [OpenRouter DeepSeek V4.1 Flash 1214](models/openrouter/deepseek-deepseek-v4.1-flash-1214.toml)
listing increased its maximum output from 393,216 to 943,718 tokens.
An offline client rehearsal reproduced a spend preparation refusal when
the saved definition exceeded the installed signed maximum. The setup
retains 393,216 until a coordinated client and signed catalog update.

[SubQ Savant](https://docs.subq.ai/endpoints/chat-completions-api/) and
[Bedrock Grok 4.7](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-xai-grok-4-7.html)
now expose shared context constraints. Neither the 4,000,000-token window
nor the 524,288-token window is a standalone output allowance. A prompt
consumes part of the window before generation begins.

Signed setup 1/4 remains at 138 deployments. The candidate differs on
96 retained routes, adds 14 and omits four. Run the
[client comparison](../docs/reference/publisher-cli.md#compare-a-candidate-with-the-client)
before preparing a setup release. Provider listings and account pings
cannot qualify visible text streams or tool round trips.

## Full catalog review 2026-12-18

This pass checked all 184 deployment records across 20 providers and
updated 158, including 119 of the 142 browser candidates. The 42 other
records remain available for review. There are 61 new source records.
The comparison with signed setup 1/4 now has 94 changes on retained
deployments, eight additions and four removals. Prices, connection
destinations, exact conformance records and the signed release are unchanged.

| Missing fact | All 184 before | All 184 after | Selected 142 after |
|---|---:|---:|---:|
| Streaming declaration | 108 | 4 | 0 |
| Structured outputs | 68 | 21 | 19 |
| Image input | 73 | 10 | 9 |
| Audio input | 151 | 78 | 73 |
| Video input | 143 | 63 | 59 |
| Parallel tool calls | 175 | 117 | 81 |
| Tool calling | 20 | 13 | 11 |
| Reasoning controls | 23 | 18 | 15 |
| Cache mode | 30 | 27 | 19 |
| Exact context | 34 | 34 | 32 |
| Exact output cap, including conditional caps | 68 | 67 | 63 |
| Price observation | 8 | 8 | 6 |

A documented restriction counts as a known fact. Each column counts
deployments, so the rows overlap. Of the 67 without exact output caps,
27 have published shorthand, 16 have a [shared context constraint](https://docs.together.ai/learn/context-windows)
and 24 have neither. A model configuration's theoretical maximum cannot
replace the serving API's limit. Of 34 without exact context sizes, 33
have shorthand and one is a deprecated NVIDIA endpoint.

- [Qwen4 Max](https://www.alibabacloud.com/help/en/model-studio/qwen4-max)
  has output caps of 262,144 tokens with thinking and 131,072 without.
  The [Token Plan guide](https://www.alibabacloud.com/help/en/model-studio/token-plan-faq)
  and the [Fireworks API](https://docs.fireworks.ai/api-reference/post-chatcompletions)
  distinguish effort from a token budget. The browser displays the alternatives
  for Qwen4 Max and the two Fireworks DeepSeek V4.1 Flash deployments.
- The [Singapore cache tables](https://www.alibabacloud.com/help/en/model-studio/context-cache)
  cover all three curated Alibaba models. A prefix can qualify from 1,024
  tokens. An observed cache price alone supplies no mode for other providers.
- [DeepInfra](https://docs.deepinfra.com/chat/reasoning) describes effort
  control for reasoning models. Four exact model listings identify reasoning
  support without listing per-model levels. Their controls stay provider-reported.
- [OpenRouter streaming](https://openrouter.ai/docs/api/reference/streaming)
  and [Bedrock Responses function calling](https://developers.openai.com/api/docs/guides/amazon-bedrock)
  are serving API claims. Only five selected streams and four tool round
  trips have exact Relavium conformance records.
- [Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle-legacy.html)
  schedules Devstral 2 and Qwen3 Coder 480B for end of life on March 30, 2027.
  [Together AI](https://docs.together.ai/docs/deprecations) scheduled both
  excluded Qwen deployments for removal on December 18, 2026. The source
  records retain the published dates without assigning a time of day.

## Reasoning and cache review 2026-12-18

The review kept the 142 selected routes and checked all 184 source records.
It updated 112 reasoning records, 45 cache records and 42 sets of limits.
The counts overlap. The setup comparison at this earlier stage had 44 differences, including
32 changes on retained routes. The signed setup and tariffs remain unchanged.

### OpenRouter

All 43 currently listed source IDs have exact model lookups and numeric
context and output limits. Of these, 32 list effort values, eight have
reasoning without an effort selector and three list no reasoning request
parameter. Follow the [gateway field definitions](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens)
when interpreting defaults. An omitted effort list means no selector.
JSON null allows all gateway levels. A token budget can be available separately.

The [Luna lookup](https://openrouter.ai/api/v1/model/openai/gpt-6-luna)
reports a 1,050,000-token context and 128,000 maximum output tokens.
Reasoning defaults to `medium` and can be disabled with `none`.
All six [endpoint records](https://openrouter.ai/api/v1/models/openai/gpt-6-luna/endpoints)
returned false for `supports_implicit_caching`. The [gateway cache guide](https://openrouter.ai/docs/guides/best-practices/prompt-caching)
documents automatic and explicit caching for GPT-5.6 and later. At 1,024
tokens, a prefix becomes eligible for caching. The listed cache writes
use the 30-minute rate of 1.25 times input. A 12-hour write costs 2.5
times input. The read rate is unchanged. A cache hit depends on routing
and prefix reuse. Luna remains outside the public browser selection.

The [GLM 5.3 Flash lookup](https://openrouter.ai/z-ai/glm-5.3-flash)
also changed its routed quote. The new observation records USD 0.042 for
input, 0.184 for output and 0.041 for cache reads per million tokens.
Prior quotes remain in the draft history.

### Route differences

- [Direct OpenAI](https://developers.openai.com/api/docs/guides/prompt-caching)
  and OpenRouter offer both 30-minute and 12-hour explicit lifetimes.
  [Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html)
  accepts only 30 minutes for those models.
- [Claude automatic caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
  requires top-level `cache_control`. [Claude Haiku 5.5 and Opus 5](https://platform.claude.com/docs/en/build-with-claude/thinking)
  accept disabled thinking only at `low`, `medium` and `high`. The V1
  candidate retains their effort controls and omits the conditional toggle.
- For DeepSeek V4.1 Flash 1214, [DeepInfra](https://deepinfra.com/deepseek-ai/DeepSeek-V4.1-Flash-1214)
  maps `medium` to `high` and `xhigh` to `max`.
  [Together](https://www.together.ai/models/deepseek-v4-1-flash-1214)
  accepts three named levels and integer effort from 1 through 100.
  No controls were inferred for Spot deployments.

That comparison recorded 19 selected routes without confirmed reasoning
controls and 22 without a confirmed cache mode. Across all drafts these
counts were 23 and 30. The source checker compared 495 fields and seven
OpenRouter endpoint inventories for the selected providers it covers.
These public lookups do not establish account access or cache hits.

## Provider review 2026-12-17

The December 17 UTC review (December 18 in Istanbul) covers 20 providers.
The [browser candidate](browser-publication.toml) selects **142 of 184 deployments**.
It retains 134 from [signed setup 1/4](../releases/stable/README.md), adds
eight and omits four. The prior 138-row setup and all source records remain
available for comparison. No client, connection or signed price changed.

### Capability and limit follow-up

The follow-up covers the same 142 routes. Optional fields appear only when
a relevant source or a conformance record supports them. For each deployment,
inspect `coverage[].missingFacts` in the [comparison report](../docs/reference/publisher-cli.md#compare-a-candidate-with-the-client).

- The [Claude Models API](https://platform.claude.com/docs/en/api/models/retrieve)
  returned 1,000,000 input tokens and 128,000 output tokens for each of the
  eight exact IDs. The API also confirmed the recorded thinking toggles
  and effort levels. Direct Claude limits apply only on the direct route.
- [SubQ](https://docs.subq.ai/endpoints/chat-completions-api/) and
  [Bedrock Grok 4.7](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-xai-grok-4-7.html)
  allow output up to the remaining shared context. Subtract input before
  budgeting generation. [Kimi K3.1 Pro Highspeed](https://platform.kimi.ai/docs/guide/kimi-k3-1-pro-quickstart.md)
  has a 1,048,576-token output ceiling, automatic caching, selectable TTL
  and three effort levels.
- Keep 27 rounded output limits as labels, including the
  [MiniMax matrix](https://platform.minimax.io/docs/guides/text-models-matrix)
  and [TokenHub table](https://cloud.tencent.com/document/product/1823/130051).
  [TokenHub DeepSeek](https://cloud.tencent.com/document/product/1823/132248)
  has four effort values with three aliases. [MiniMax M4 Highspeed](https://cloud.tencent.com/document/product/1823/132246)
  on that service rejects disabling thinking.
- [MiniMax](https://platform.minimax.io/docs/api-reference/text-prompt-caching)
  documents automatic prefix reuse. [Together](https://docs.together.ai/docs/inference/chat/prompt-caching)
  applies caching automatically to serverless inference. This establishes
  the Spot cache mode while its cache price stays open. The [Together
  reasoning guide](https://docs.together.ai/docs/inference/chat/reasoning)
  also lists MiniMax M3.1 Flash as hybrid.
- Of 43 listed OpenRouter offers in the source, 20 had a nonempty endpoint
  set with implicit caching reported by every upstream. Four are in the
  browser selection. A mixed response, an empty list or a negative flag
  cannot establish a model-wide mode. Save the exact response for each
  [endpoint lookup](https://openrouter.ai/docs/api/api-reference/endpoints/list-all-endpoints-for-a-model)
  under the SHA-256 of its URL and pass `--endpoints "$captures"` to the
  offline checker to review the selected routes again.

Thirty short account checks succeeded across four providers during the
follow-up. Seventeen native pings checked request acceptance. Thirteen
direct Responses calls returned visible text. These observations are
account-specific and grant no streaming or tool eligibility. The signed
setup comparison at that stage had 31 changes, including 19 metadata changes on retained
rows. The archived setup and its four exact tool proofs are unchanged.

### Additions to the browser candidate

These are additions to Relavium's selection. Some IDs predate this review.
Each row uses the provider's existing Chat Completions route. The
[tariff observations](pricing-observations.md#december-17-review) remain
outside runtime billing.

| Provider and exact ID | Context | Maximum output | Source finding |
| --- | ---: | ---: | --- |
| [Fireworks AI `accounts/fireworks/models/minimax-m4`](https://fireworks.ai/models/fireworks/minimax-m4) | ~1040K | — | The December 16 serverless card lists image input and function calling. The [library](https://fireworks.ai/models) shows 1,048,576. Retain the card's shorthand pending confirmation of usable capacity. |
| [OpenRouter `mistralai/mistral-5-flash`](https://openrouter.ai/api/v1/model/mistralai/mistral-5-flash) | 1,048,576 | 262,144 | The December 17 listing advertises image input, structured output, tools and mandatory reasoning with low, high and max effort. |
| [OpenRouter `mistralai/mistral-5-nano`](https://openrouter.ai/api/v1/model/mistralai/mistral-5-nano) | 1,048,576 | 262,144 | The same advertised controls apply to Nano. Each ID has its own source and price. |
| [OpenRouter `meta/muse-ember-1.1`](https://openrouter.ai/api/v1/model/meta/muse-ember-1.1) | 1,048,576 | 943,718 | Paid route with image, audio and video input. Keep this ID and output cap separate from the free variant and Meta's direct API. |
| [Tencent TokenHub `deepseek-v4.1-flash-1214`](https://cloud.tencent.com/document/product/1823/130051) | ~1M | ~384K | The [protocol matrix](https://cloud.tencent.com/document/product/1823/130079) lists this version separately from direct supply via `deepseek/deepseek-flash`. The output shorthand is 384K. |
| [Together AI `deepseek-ai/DeepSeek-V4.1-Flash-1214`](https://docs.together.ai/docs/changelog) | 1,000,000 | — | The December 15 entry confirms functions and structured output on the standard route. |
| [Together AI `deepseek-ai/DeepSeek-V4.1-Flash-1214-spot`](https://docs.together.ai/docs/serverless/models) | 1,048,576 | — | The Spot row leaves tools, structured output and cache pricing unspecified. Keep those fields unknown. |
| [Z.ai `glm-5.3-flashx-legal`](https://docs.z.ai/guides/vlm/glm-5.3-flash) | ~1M | 131,072 | The [Chat Completions reference](https://docs.z.ai/api-reference/llm/chat-completion) names this variant, the Flash series effort levels and the exact output ceiling. |

### Four routes outside the new selection

- OpenRouter's model list omitted both [Qwen3.8 Flash Next](https://openrouter.ai/qwen/qwen3.8-flash-next)
  and [free Muse Ember 1.1](https://openrouter.ai/meta/muse-ember-1.1:free).
  The single-model calls returned HTTP 404. The [Qwen endpoints](evidence/openrouter-qwen-qwen3.8-flash-next-endpoints-2026-12-17.json)
  and [free Muse endpoints](evidence/openrouter-meta-muse-ember-1.1-free-endpoints-2026-12-17.json)
  both returned empty lists. Recheck before restoring either ID. No permanent
  retirement or automatic transition to paid routing is assumed.
  [EVREN's Qwen route](models/evren/qwen3.8-flash-next.toml) retains its own proof.
- Together AI's [serverless list](https://docs.together.ai/docs/serverless/models)
  omits `Qwen/Qwen3.8-Flash` and `Qwen/Qwen4-Max`. Its
  [removal schedule](https://docs.together.ai/docs/deprecations) gives
  December 18 without a cutoff time or recommended replacement. Retain the
  deprecated records and historical prices in the draft.

### OpenRouter draft review

The [second inventory observation](evidence/openrouter-public-inventory-recheck-2026-12-17.json)
also covered the 36 listed OpenRouter drafts outside the public selection.
Twenty drafts gained advertised capabilities, including 17 with video input,
six with parallel tool calls and one with structured output (MiniMax M4).
The counts overlap. Seven draft quotes changed, four on models with
capability updates. These are gaps in the earlier records. The listing
does not establish when a feature launched. The [review pins](../test/fixtures/catalog-comparison-v1/pins.json)
identify the individual deployments. No bulk inventory claim enters
the public projection or grants runtime tool eligibility.

### Checks across the 20 providers

The [offline checker](../scripts/check_public_inventory.py) reported 11 differences
against the prior selection, including the two missing OpenRouter IDs. After
review it matched 472 fields across 5 EVREN, 13 DeepInfra and 7 OpenRouter
deployments. Each selected OpenRouter model also had a matching single-model
lookup and at least one listed endpoint. See the [capture procedure](#provider-review-2026-12-15).
The initial inventory pass used public documentation, model cards and
credential-free feeds. The separate follow-up above records the scope of
authenticated checks.

| Provider | Additional checks |
| --- | --- |
| [Alibaba](https://www.alibabacloud.com/help/en/model-studio/qwen-code) | The Singapore Token Plan guide lists the three selected Qwen models. |
| [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/models-api-compatibility.html) | All 28 IDs occur on the provider cards. Devstral 2 and Qwen3 Coder 480B remain legacy. The [India Haiku profile](https://docs.aws.amazon.com/bedrock/latest/userguide/doc-history.html) is outside the Oregon routes. |
| [Anthropic](https://platform.claude.com/docs/en/about-claude/model-deprecations) | All eight selected Claude IDs remain active. The [December 16–17 changes](https://platform.claude.com/docs/en/release-notes/overview) concern platform features. |
| [DeepInfra](https://api.deepinfra.com/models/list) | The 13 selected entries have no deprecation or replacement marker. No newer text-generation listing followed Flash 1214. |
| [DeepSeek](https://api-docs.deepseek.com/quick_start/pricing/) | The Flash and Pro IDs still resolve in documentation to 1214 and 0813 respectively. |
| [EVREN](https://api.ssyz.org.tr/api/v1/public/llm-stats) | Five concrete chat IDs remain. Exclude the auto router and non-chat tasks. |
| [Fireworks AI](https://docs.fireworks.ai/serverless/pricing) | The four prior serverless model pages remain available. The [GLM 5.3 change](https://docs.fireworks.ai/updates/changelog) covers training. |
| [Gemini](https://aistudio.google.com/docs/models) | All seven remain listed. [Live 1 and Live Duplex 1](https://aistudio.google.com/docs/changelog) need realtime protocols. The Argon redirect concerns an unselected ID. |
| [Meta](https://dev.meta.ai/docs/choose-a-model) | All six standard IDs remain. The [December 16 removals](https://dev.meta.ai/docs/pricing-rate-limits) affect Contributor variants. |
| [MiniMax](https://platform.minimax.io/docs/guides/text-models-matrix) | The matrix still covers the five selected IDs. US hosting uses a separate origin. |
| [Moonshot AI](https://platform.kimi.ai/docs/models) | All three K3 IDs remain. The upcoming K2 retirement affects a different series. |
| [NVIDIA](https://integrate.api.nvidia.com/v1/models) | The three selected Nemotron IDs remain. The excluded Super 120B is absent. Decision 8B lists dedicated decision endpoints. |
| [OpenAI](https://developers.openai.com/api/docs/models/all) | All 13 model pages match the recorded context and output limits. The [changelog](https://developers.openai.com/api/docs/changelog) still lists GPT-6.3 Astra as the latest general release. |
| [OpenRouter](https://openrouter.ai/api/v1/models) | The two Mistral models return text. Lyria 4 produces music. Bulk inventory stays outside the browser. |
| [SubQ](https://docs.subq.ai/using-the-api/models/) | Savant 1.4 retains its preview terms and mandatory reasoning. Snap uses Decisions. |
| [Tencent TokenHub](https://cloud.tencent.com/document/product/1823/130079) | The matrix retains all four prior IDs. Singapore and Guangzhou use distinct keys. |
| [Together AI](https://docs.together.ai/docs/serverless/models) | Context, base token rates, function calling and structured output match the 12 retained IDs. Qwen4 35B A3B's [new entry](https://docs.together.ai/docs/changelog) covers post-training. |
| [xAI](https://docs.grok.com/developers/pricing) | Six Grok IDs and both price tiers remain listed. The [ramp limit](https://docs.grok.com/developers/release-notes) concerns request volume. |
| [Xiaomi](https://mimo.mi.com/docs/en-US/api/chat/openai-api-post) | The three V2.6 IDs remain. Their individual model pages still quote the recorded token rates. |
| [Z.ai](https://docs.z.ai/guides/overview/pricing) | The four prior GLM prices match. The Legal variant has a separate row. |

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
| Alibaba Qwen | [Model Studio Singapore Token Plan](providers/alibaba.toml) · Qwen4 Max, Qwen4 35B A3B, Qwen3.8 Max and Flash | [OpenRouter](models/openrouter/qwen-qwen4-max.toml), [Together AI](models/togetherai/qwen-qwen4-max.toml), [DeepInfra](models/deepinfra/qwen-qwen3.8-27b.toml), [Amazon Bedrock](models/amazon-bedrock/qwen.qwen3-coder-next.toml) |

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
