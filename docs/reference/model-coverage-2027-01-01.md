# Deployment audit · 2027-01-01 (Istanbul)

The [source review](../../curation/model-coverage.md#inventory-refresh-2027-01-01) covers 242 exact routes across 20 providers.
Follow an ID to inspect its sources, parameters and dated prices. For a fresh machine-readable
review, run `python3.11 -B scripts/compare_catalog.py curation` and inspect `coverage`.

- **Selection** compares the browser candidate with signed setup 1/4. They share 131 routes.
  Another 63 appear only in the browser, seven only in setup and 41 only in the draft.
  Use **In signed setup 1/4** in the public browser to filter by exact route.
  Check the installed generation with `relavium catalog status` before choosing a model.
- **Stream** requires an observed visible text stream on the exact profile. Three selected and two archived deployments have this proof.
  **Tools** records a completed tool round trip on three selected deployments and one archived deployment. Reported means the provider lists support.
  Documented means the API guide describes it. Neither guarantees access with a particular key.
- **Context / output** uses tokens. K and M preserve approximate provider labels.
  Shared means input and output draw on one window. A default budget may be adjustable.
- **Cache** shows the documented method or an endpoint observation. Fractions count active
  endpoints reporting implicit caching. Prefix hits alone leave activation open.
- **Reasoning** summarizes available controls. A model that always reasons may still lack
  published settings. Follow its ID for permitted combinations, aliases and token budgets.
- **Price** counts dated observations in the draft, including historical quotes.
  The browser excludes superseded observations. All current quotes for selected routes are visible.
  Plan credits and developer access describe the billing arrangement
  when a provider gives no unit price. They do not set a token rate.
  No prices in this table activate runtime billing.
- **Open fields** lists outstanding data. A dash in another column means no qualifying record.
  A missing declaration does not establish that a feature is unsupported.
  A dash under open fields means the tracked metadata is complete, independent of live tests.

## Coverage

| Outstanding field | Browser (194) | All (242) |
|---|---:|---:|
| Cache activation | 21 | 29 |
| Reasoning controls | 19 | 22 |
| Tool support | 9 | 11 |
| Exact context | 33 | 34 |
| Exact output cap | 82 | 89 |
| No cap or shared constraint | 12 | 13 |
| Streaming declaration | 0 | 4 |
| Structured output | 12 | 14 |
| Image input | 6 | 7 |
| Audio input | 32 | 39 |
| Video input | 22 | 26 |
| Parallel tools | 79 | 97 |
| Price observation | 7 | 9 |

Counts overlap. Of 89 routes lacking an exact output cap, 28 publish a
shorthand value and 48 share the context window. The remaining 13 include
six xAI Responses routes with a documented default for visible tokens.
The other seven have no output limit on file. Of 34 missing an exact context
size, 33 have a published approximation. Across all 242 routes, 88 have
no gaps in the fields above and 154 have at least one open field.
The browser selection contains 130 with at least one open field.
These counts include archived routes.

## Gaps by provider

The 194 browser candidates have 49 unresolved questions about request
parameters on 37 routes. All 49 have [source-linked instructions](#request-guidance)
in the model records and the browser. The instructions leave capability
filters, account access and conformance unchanged.

| Provider | Affected browser routes | Cache activation | Reasoning controls | Tool support |
|---|---:|---:|---:|---:|
| Amazon Bedrock | 9 | 8 | 4 | 7 |
| Together AI | 7 | 0 | 7 | 1 |
| Fireworks AI | 8 | 0 | 8 | 0 |
| NVIDIA NIM | 3 | 3 | 0 | 0 |
| Tencent TokenHub | 3 | 3 | 0 | 0 |
| Xiaomi MiMo | 3 | 3 | 0 | 0 |
| OpenRouter | 3 | 3 | 0 | 1 |
| DeepInfra | 1 | 1 | 0 | 0 |
| **Total** | **37** | **21** | **19** | **9** |

The full draft has 46 routes with open questions in those three fields.
Four of the nine additional routes have active OpenRouter endpoint
snapshots. The remaining five are archived. The price column reflects
187 routes with published rates, four using plan credits and three
covered by free developer access in the browser.

## Access requirements

Fourteen browser rows carry access notices. The [Claude API policy](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention)
covers Opus 5.6 and Fable 5, 5.1 and 5.2. The Bedrock Messages routes for
[Opus 5.6](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-opus-5-6.html)
and [Fable 5.2](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-fable-5-2.html)
have their own retention rules. Check the applicable policy before use.

[Bedrock lifecycle rules](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle.html)
limit Kimi K3, GLM 5.3, Devstral 2 and Qwen3 Coder 480B to existing customers.
Kimi K3 and GLM 5.3 retire on January 30, 2027. Devstral 2 and Qwen3 Coder
480B retire on March 30, 2027. GLM 5.4 requires account eligibility.
[Qwen4 35B A3B](https://www.alibabacloud.com/help/en/model-studio/qwen-code)
requires a Singapore Token Plan key on this route. Separately, ten Bedrock
Responses cards specify non-streaming requests for JSON Schema.
[Particle-1 free](https://openrouter.ai/docs/api/reference/limits) shares the account request allowance.

[Fireworks Muse Spark Open](https://docs.fireworks.ai/serverless/pricing) uses US-only
capacity on Standard. Its Ultra-fast preview uses a separate router without
that location guarantee. [Grok 5 Beta](https://docs.grok.com/developers/grok-5-beta)
is limited to invited enterprise teams. It stays outside the selection.
The 128,000-token default on the beta includes reasoning and tool calls.

Another notice covers direct [Savant 1.5 early access](https://docs.subq.ai/using-the-api/models/).
It stays in the draft. OpenRouter lists a separate active service with a
32,768-token output cap, including reasoning. The API identifier and
limits are specific to the selected provider.

On direct [Savant chat](https://docs.subq.ai/endpoints/chat-completions-api/)
the shared output budget covers reasoning and the answer. The service
can bill reasoning tokens even when the answer is empty. SubQ recommends
omitting `max_tokens` or setting it above 16,000. This advice leaves the
standalone output limit open.

**Exact context and output limits** matches 105 browser routes with a
single numeric value for each limit. The other 89 lack at least one of
these values. The custom-route text probe needs both. This filter checks
the browser records. It cannot check the installed definitions, credentials,
rates or quota.

## How to read the remaining gaps

The public candidate has no token quote for four Alibaba Token Plan and
three hosted NVIDIA NIM routes. [Pricing review](../../curation/pricing-observations.md#january-1-refresh)
explains the scope of each exception. The two other draft gaps are
the unavailable Fireworks serverless GPT OSS and retired NVIDIA Super 120B.

A model card may cover several interfaces. For example, a client-side tool
claim for Bedrock Mantle does not establish support on Bedrock Runtime.
A capability listed for a standard deployment also needs separate evidence
on Spot, Fast, TEE and free variants. The OpenRouter endpoint table below counts
active endpoints whose parameter lists include both tools and parallel
calls. Zero reports leave support open. The source links in each model
record identify the exact response, its retrieval time and hash.

For example, [GPT-6 Luna](https://openrouter.ai/api/v1/models/openai/gpt-6-luna/endpoints)
has zero of six implicit cache flags set. The [gateway guide](https://openrouter.ai/docs/guides/best-practices/prompt-caching)
documents both automatic and explicit caching from 1,024 tokens for this
family. The observed flag count describes the endpoint response. A caller
needs actual cache usage to determine whether a prefix was reused.

The [MiMo V2.6 Pro example](https://mimo.mi.com/docs/en-US/quick-start/usage-guide/multimodal-understanding/image-understanding.md)
reports 1,024 cached tokens in an image request with no cache setting.
It does not specify a general activation rule for the three MiMo routes.

## Route details

### Alibaba Cloud Model Studio (Singapore Token Plan) (4 of 4 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`qwen3.8-flash`](../../curation/models/alibaba/qwen3.8-flash.toml) | Both | — | Documented | 1000000 / 131072 | Auto + explicit ≥1024 · TTL 5m | Default xhigh, none / low / medium / xhigh, toggle, budget | Plan credits | price observation |
| [`qwen3.8-max`](../../curation/models/alibaba/qwen3.8-max.toml) | Both | — | Documented | 1000000 / 131072 | Auto + explicit ≥1024 · TTL 5m | Default xhigh, none / low / medium / xhigh, toggle, budget | Plan credits | price observation |
| [`qwen4-35b-a3b`](../../curation/models/alibaba/qwen4-35b-a3b.toml) | Browser only · check access | — | Documented | 1000000 / 256K thinking, 128K off | Auto + explicit ≥1024 · TTL 5m, 60m | Default high, none / low / high / xhigh, toggle, budget | Plan credits | exact output cap, price observation |
| [`qwen4-max`](../../curation/models/alibaba/qwen4-max.toml) | Both | — | Documented | 1000000 / 262144 thinking, 131072 off | Auto + explicit ≥1024 · TTL 5m, 60m | Default high, none / low / high / xhigh, toggle, budget | Plan credits | price observation |

### Amazon Bedrock (US West Oregon) (38 of 38 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`deepseek.v3.2`](../../curation/models/amazon-bedrock/deepseek.v3.2.toml) | Both | — | — | 164K / 8K | — | — | 3 | cache activation, reasoning controls, tool support, exact context, exact output cap, parallel tools |
| [`global.amazon.ergo-1.0`](../../curation/models/amazon-bedrock/global.amazon.ergo-1.0.toml) | Both | — | Documented | 1048568 / 131072 | Auto | low / medium / high / xhigh / max | 2 | video input, parallel tools |
| [`global.moonshotai.kimi-k3.2-flash`](../../curation/models/amazon-bedrock/global.moonshotai.kimi-k3.2-flash.toml) | Browser only | — | Documented | 1M / — | Auto + explicit ≥256 · TTL ≥30m | Always on, Default max, low / medium / high / xhigh / max | 3 | exact context, no cap or shared constraint, parallel tools |
| [`minimax.minimax-m2.5`](../../curation/models/amazon-bedrock/minimax.minimax-m2.5.toml) | Both | — | — | 196K / 8K | — | — | 3 | cache activation, reasoning controls, tool support, exact context, exact output cap, parallel tools |
| [`mistral.devstral-2-123b`](../../curation/models/amazon-bedrock/mistral.devstral-2-123b.toml) | Both · check access · deprecated | — | — | 256K / 32K | — | — | 3 | cache activation, reasoning controls, tool support, exact context, exact output cap, parallel tools |
| [`mistral.mistral-large-3-675b-instruct`](../../curation/models/amazon-bedrock/mistral.mistral-large-3-675b-instruct.toml) | Both | — | — | 256K / 32K | Auto | — | 3 | reasoning controls, tool support, exact context, exact output cap, parallel tools |
| [`nvidia.nemotron-super-3-120b`](../../curation/models/amazon-bedrock/nvidia.nemotron-super-3-120b.toml) | Both | — | — | 256K / 32K | — | none / low / medium / high | 3 | cache activation, tool support, exact context, exact output cap, parallel tools |
| [`openai.gpt-oss-120b-1:0`](../../curation/models/amazon-bedrock/openai.gpt-oss-120b-1-0.toml) | Both | — | — | 128000 / 16K | — | Default on, low / medium / high | 3 | cache activation, tool support, exact output cap, structured output, parallel tools |
| [`openai.gpt-oss-20b-1:0`](../../curation/models/amazon-bedrock/openai.gpt-oss-20b-1-0.toml) | Both | — | — | 128000 / 16K | — | Default on, low / medium / high | 3 | cache activation, tool support, exact output cap, parallel tools |
| [`qwen.qwen3-coder-480b-a35b-v1:0`](../../curation/models/amazon-bedrock/qwen.qwen3-coder-480b-a35b-v1-0.toml) | Both · check access · deprecated | — | Documented | 256K / 16K | — | Unsupported | 3 | cache activation, exact context, exact output cap, parallel tools |
| [`us.moonshotai.kimi-k3`](../../curation/models/amazon-bedrock/us.moonshotai.kimi-k3.toml) | Both · check access · deprecated | — | Documented | 1M / — | Auto + explicit ≥256 · TTL ≥30m | Default max, none / low / medium / high / xhigh / max | 3 | exact context, no cap or shared constraint, parallel tools |
| [`us.moonshotai.kimi-k3.1`](../../curation/models/amazon-bedrock/us.moonshotai.kimi-k3.1.toml) | Both | — | Documented | 1M / — | Auto + explicit ≥256 · TTL ≥30m | Default max, none / low / medium / high / xhigh / max | 3 | exact context, no cap or shared constraint, parallel tools |
| [`us.moonshotai.kimi-k3.2-flash`](../../curation/models/amazon-bedrock/us.moonshotai.kimi-k3.2-flash.toml) | Browser only | — | Documented | 1M / — | Auto + explicit ≥256 · TTL ≥30m | Always on, Default max, low / medium / high / xhigh / max | 3 | exact context, no cap or shared constraint, parallel tools |
| [`us.xai.grok-4.7`](../../curation/models/amazon-bedrock/us.xai.grok-4.7.toml) | Both | — | Documented | 524288 / shared | Auto | Default high, low / medium / high / xhigh | 3 | exact output cap, parallel tools |
| [`us.zai.glm-5.3`](../../curation/models/amazon-bedrock/us.zai.glm-5.3.toml) | Both · check access · deprecated | — | Documented | 1M / 128K | Auto + explicit ≥1024 · TTL ≥30m | Always on, Default max, low / medium / high / xhigh / max | 3 | exact context, exact output cap, parallel tools |
| [`us.zai.glm-5.4`](../../curation/models/amazon-bedrock/us.zai.glm-5.4.toml) | Both · check access | — | Documented | 1M / 128K | Auto + explicit ≥1024 · TTL ≥30m | Always on, Default max, low / high / max | 3 | exact context, exact output cap, parallel tools |
| [`qwen.qwen3-coder-next`](../../curation/models/amazon-bedrock/qwen.qwen3-coder-next.toml) · mantle-chat | Both | — | Documented | 256K / 16K | — | Unsupported | 1 | cache activation, exact context, exact output cap, structured output, parallel tools |
| [`google.gemma-4-26b-a4b`](../../curation/models/amazon-bedrock/google.gemma-4-26b-a4b.toml) · mantle-openai-chat | Both | — | Documented | 256K / — | Auto | effort forwarded | 3 | exact context, no cap or shared constraint, structured output |
| [`google.gemma-4-31b`](../../curation/models/amazon-bedrock/google.gemma-4-31b.toml) · mantle-openai-chat | Both | — | Documented | 256K / — | Auto | effort forwarded | 3 | exact context, no cap or shared constraint, structured output |
| [`us.anthropic.claude-fable-5-2`](../../curation/models/amazon-bedrock/us.anthropic.claude-fable-5-2.toml) · messages | Both · check access | — | Documented | 1M / 128K | Explicit ≥512 · TTL 5m, 60m | Always on, Default high, low / medium / high / xhigh / max | 2 | exact context, exact output cap, parallel tools |
| [`us.anthropic.claude-haiku-5-5`](../../curation/models/amazon-bedrock/us.anthropic.claude-haiku-5-5.toml) · messages | Both | — | Documented | 1M / 128K | Explicit ≥512 · TTL 5m, 60m | Default medium, low / medium / high / xhigh / max, toggle | 4 | exact context, exact output cap, parallel tools |
| [`us.anthropic.claude-opus-5-5`](../../curation/models/amazon-bedrock/us.anthropic.claude-opus-5-5.toml) · messages | Both | — | Documented | 1M / 128K | Explicit ≥512 · TTL 5m, 60m | Always on, Default medium, low / medium / high / xhigh / max | 2 | exact context, exact output cap, parallel tools |
| [`us.anthropic.claude-opus-5-6`](../../curation/models/amazon-bedrock/us.anthropic.claude-opus-5-6.toml) · messages | Browser only · check access | — | Documented | 1M / 128K | Explicit ≥512 · TTL 5m, 60m | Always on, Default medium, low / medium / high / xhigh / max | 1 | exact context, exact output cap, parallel tools |
| [`us.anthropic.claude-sonnet-5-5`](../../curation/models/amazon-bedrock/us.anthropic.claude-sonnet-5-5.toml) · messages | Both | — | Documented | 1M / 128K | Explicit ≥512 · TTL 5m, 60m | Always on, Default high, low / medium / high / xhigh / max | 2 | exact context, exact output cap, parallel tools |
| [`us.anthropic.claude-sonnet-5-6`](../../curation/models/amazon-bedrock/us.anthropic.claude-sonnet-5-6.toml) · messages | Browser only | — | Documented | 1M / 128K | Explicit ≥512 · TTL 5m, 60m | Always on, Default medium, low / medium / high / xhigh / max | 1 | exact context, exact output cap, parallel tools |
| [`global.openai.gpt-6.1-terra`](../../curation/models/amazon-bedrock/global.openai.gpt-6.1-terra.toml) · responses | Browser only | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m | effort forwarded | 2 | parallel tools |
| [`global.openai.gpt-6.2-astra`](../../curation/models/amazon-bedrock/global.openai.gpt-6.2-astra.toml) · responses | Browser only | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m | effort forwarded | 4 | parallel tools |
| [`global.openai.gpt-6.2-sol`](../../curation/models/amazon-bedrock/global.openai.gpt-6.2-sol.toml) · responses | Browser only | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m | effort forwarded | 2 | parallel tools |
| [`global.openai.gpt-6.3-astra`](../../curation/models/amazon-bedrock/global.openai.gpt-6.3-astra.toml) · responses | Both | — | Documented | 1050000 / 130000 | Auto + explicit ≥1024 · TTL 30m | effort forwarded | 2 | parallel tools |
| [`us.openai.gpt-5.6-terra`](../../curation/models/amazon-bedrock/us.openai.gpt-5.6-terra.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m | effort forwarded | 2 | parallel tools |
| [`us.openai.gpt-6-astra`](../../curation/models/amazon-bedrock/us.openai.gpt-6-astra.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m | effort forwarded | 4 | parallel tools |
| [`us.openai.gpt-6-luna`](../../curation/models/amazon-bedrock/us.openai.gpt-6-luna.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m | none / low / medium / high / xhigh / max | 2 | parallel tools |
| [`us.openai.gpt-6-sol`](../../curation/models/amazon-bedrock/us.openai.gpt-6-sol.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m | none / low / medium / high / xhigh / max | 2 | parallel tools |
| [`us.openai.gpt-6.1-sol`](../../curation/models/amazon-bedrock/us.openai.gpt-6.1-sol.toml) · responses | Both | — | Documented | 1M / 131072 | Auto + explicit ≥1024 · TTL 30m | effort forwarded | 4 | exact context, parallel tools |
| [`us.openai.gpt-6.1-terra`](../../curation/models/amazon-bedrock/us.openai.gpt-6.1-terra.toml) · responses | Browser only | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m | effort forwarded | 2 | parallel tools |
| [`us.openai.gpt-6.2-astra`](../../curation/models/amazon-bedrock/us.openai.gpt-6.2-astra.toml) · responses | Browser only | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m | effort forwarded | 4 | parallel tools |
| [`us.openai.gpt-6.2-sol`](../../curation/models/amazon-bedrock/us.openai.gpt-6.2-sol.toml) · responses | Browser only | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m | effort forwarded | 2 | parallel tools |
| [`us.openai.gpt-6.3-astra`](../../curation/models/amazon-bedrock/us.openai.gpt-6.3-astra.toml) · responses | Both | — | Documented | 1050000 / 130000 | Auto + explicit ≥1024 · TTL 30m | effort forwarded | 2 | parallel tools |

### Anthropic (10 of 10 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`claude-fable-5`](../../curation/models/anthropic/claude-fable-5.toml) | Both · check access | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 · TTL 5m, 60m | Always on, Default high, low / medium / high / xhigh / max | 1 | — |
| [`claude-fable-5-1`](../../curation/models/anthropic/claude-fable-5-1.toml) | Both · check access | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 · TTL 5m, 60m | Always on, Default high, low / medium / high / xhigh / max | 1 | — |
| [`claude-fable-5-2`](../../curation/models/anthropic/claude-fable-5-2.toml) | Both · check access | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 · TTL 5m, 60m | Always on, Default high, low / medium / high / xhigh / max | 1 | — |
| [`claude-haiku-5-5`](../../curation/models/anthropic/claude-haiku-5-5.toml) | Both | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 · TTL 5m, 60m | Default medium, low / medium / high / xhigh / max, toggle | 2 | — |
| [`claude-opus-5`](../../curation/models/anthropic/claude-opus-5.toml) | Both | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 · TTL 5m, 60m | Default high, low / medium / high / xhigh / max, toggle | 1 | — |
| [`claude-opus-5-5`](../../curation/models/anthropic/claude-opus-5-5.toml) | Both | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 · TTL 5m, 60m | Always on, Default medium, low / medium / high / xhigh / max | 1 | — |
| [`claude-opus-5-6`](../../curation/models/anthropic/claude-opus-5-6.toml) | Browser only · check access | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 · TTL 5m, 60m | Always on, Default medium, low / medium / high / xhigh / max | 1 | — |
| [`claude-sonnet-5`](../../curation/models/anthropic/claude-sonnet-5.toml) | Both | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥1024 · TTL 5m, 60m | Default high, low / medium / high / xhigh / max, toggle | 1 | — |
| [`claude-sonnet-5-5`](../../curation/models/anthropic/claude-sonnet-5-5.toml) | Both | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 · TTL 5m, 60m | Always on, Default high, low / medium / high / xhigh / max | 1 | — |
| [`claude-sonnet-5-6`](../../curation/models/anthropic/claude-sonnet-5-6.toml) | Browser only | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 · TTL 5m, 60m | Always on, Default medium, low / medium / high / xhigh / max | 1 | — |

### DeepInfra (17 of 18 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`MiniMaxAI/MiniMax-M3`](../../curation/models/deepinfra/minimaxai-minimax-m3.toml) | Both | — | Reported | 524288 / 131072 | Auto | Default on, effort forwarded | 2 | audio input |
| [`Qwen/Qwen3.8-27B`](../../curation/models/deepinfra/qwen-qwen3.8-27b.toml) | Both | — | Reported | 262144 / shared | Auto | Default on, low / medium / xhigh, toggle | 7 | exact output cap, audio input |
| [`Qwen/Qwen4-35B-A3B`](../../curation/models/deepinfra/qwen-qwen4-35b-a3b.toml) | Both | — | Documented | 1048576 / shared | Auto | none / low / high / xhigh | 2 | exact output cap, audio input |
| [`deepseek-ai/DeepSeek-V4-Pro`](../../curation/models/deepinfra/deepseek-ai-deepseek-v4-pro.toml) | Both | — | Reported | 1048576 / 393216 | Auto | toggle | 3 | image input, audio input, video input |
| [`deepseek-ai/DeepSeek-V4.1-Flash`](../../curation/models/deepinfra/deepseek-ai-deepseek-v4.1-flash.toml) | Both | — | Reported | 1048576 / 393216 | Auto | toggle | 7 | — |
| [`deepseek-ai/DeepSeek-V4.1-Flash-1214`](../../curation/models/deepinfra/deepseek-ai-deepseek-v4.1-flash-1214.toml) | Both | — | Documented | 1048576 / 393216 | Auto | Default high, none / low / high / max | 3 | — |
| [`google/gemma-4-31B-it`](../../curation/models/deepinfra/google-gemma-4-31b-it.toml) | Both | — | Reported | 262144 / shared | Auto | toggle | 3 | exact output cap |
| [`inclusionAI/Ling-3.2-flash`](../../curation/models/deepinfra/inclusionai-ling-3.2-flash.toml) | Setup only · archived | — | Documented | 262144 / shared | Auto | none | 1 | exact output cap |
| [`inclusionAI/Ling-3.3-flash`](../../curation/models/deepinfra/inclusionai-ling-3.3-flash.toml) | Browser only | — | Documented | 262144 / shared | Auto | Default on, none | 1 | exact output cap |
| [`meta-models/Muse-Glimmer-1.5-30B`](../../curation/models/deepinfra/meta-models-muse-glimmer-1.5-30b.toml) | Browser only | — | Documented | 1048576 / shared | Auto | Default xhigh, low / medium / high / xhigh | 1 | exact output cap |
| [`moonshotai/Kimi-K3.1-Pro`](../../curation/models/deepinfra/moonshotai-kimi-k3.1-pro.toml) | Both | — | Documented | 1048576 / 943718 | Auto | none / minimal / low / medium / high / xhigh / max, toggle | 5 | — |
| [`nvidia/NVIDIA-Nemotron-3-Super-120B-A12B`](../../curation/models/deepinfra/nvidia-nvidia-nemotron-3-super-120b-a12b.toml) | Both | — | Reported | 262144 / shared | Auto | Default on, effort forwarded | 3 | exact output cap, image input, audio input, video input |
| [`nvidia/NVIDIA-Nemotron-3.5-Super-VL`](../../curation/models/deepinfra/nvidia-nvidia-nemotron-3.5-super-vl.toml) | Both | — | Reported | 262144 / shared | Auto | Default on, effort forwarded | 1 | exact output cap |
| [`openai/gpt-oss-120b`](../../curation/models/deepinfra/openai-gpt-oss-120b.toml) | Both | — | Reported | 131072 / 131072 | Auto | low / medium / high | 1 | image input, audio input, video input |
| [`salesforce-sovereign-intelligence/SOV-Omni-1-Mini`](../../curation/models/deepinfra/salesforce-sovereign-intelligence-sov-omni-1-mini.toml) | Browser only | — | Documented | 32768 / shared | — | Default off, none / medium | 1 | cache activation, exact output cap, parallel tools |
| [`tencent/Hy4.1-flash`](../../curation/models/deepinfra/tencent-hy4.1-flash.toml) | Browser only | — | Documented | 1048576 / 131072 | Auto | Default off, high | 2 | — |
| [`zai-org/GLM-5.3-Flash`](../../curation/models/deepinfra/zai-org-glm-5.3-flash.toml) | Both | — | Reported | 1048576 / 1048576 | Auto | Default on, effort forwarded | 1 | audio input |
| [`zai-org/GLM-5.4`](../../curation/models/deepinfra/zai-org-glm-5.4.toml) | Browser only | — | Documented | 1000000 / 131072 | Auto | Always on, Default max, low / high / max | 1 | — |

### DeepSeek (2 of 2 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`deepseek-flash`](../../curation/models/deepseek/deepseek-flash.toml) | Both | — | Documented | 1048576 / 393216 | Auto | Default high, none / low / high / max, toggle | 2 | — |
| [`deepseek-v4-pro`](../../curation/models/deepseek/deepseek-v4-pro.toml) | Both | — | Documented | 1048576 / 393216 | Auto | Default high, none / low / high / max, toggle | 2 | parallel tools |

### EVREN (4 of 6 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`deepseek-v4.1-flash`](../../curation/models/evren/deepseek-v4.1-flash.toml) | Both | Tested | Tested | 1048576 / 65536 | Auto | toggle, effort forwarded | 2 | audio input, parallel tools |
| [`gemma-4-26b-moe`](../../curation/models/evren/gemma-4-26b-moe.toml) | Browser only | — | Reported | 262144 / 16384 | Auto | toggle | 2 | audio input, video input, parallel tools |
| [`gemma-4-31b`](../../curation/models/evren/gemma-4-31b.toml) | Setup only · archived | Tested | Tested | 262144 / 16384 | Auto | toggle | 2 | audio input, parallel tools |
| [`glm-5.3`](../../curation/models/evren/glm-5.3.toml) | Setup only · archived | Tested | Reported | 524288 / 16384 | Auto | toggle, effort forwarded | 2 | audio input, parallel tools |
| [`qwen3-vl-30b`](../../curation/models/evren/qwen3-vl-30b.toml) | Both | Tested | Tested | 262144 / 16384 | Auto | Unsupported | 2 | audio input, parallel tools |
| [`qwen3.8-flash-next`](../../curation/models/evren/qwen3.8-flash-next.toml) | Both | Tested | Tested | 262144 / 16384 | Auto | toggle, effort forwarded | 2 | audio input, parallel tools |

### Fireworks AI (14 of 15 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`accounts/fireworks/models/deepseek-v4p1-flash`](../../curation/models/fireworks-ai/accounts-fireworks-models-deepseek-v4p1-flash.toml) | Both | — | Documented | 1048576 / shared | Auto | Default high, none / low / high / max, budget, 1–100 | 3 | exact output cap, audio input, video input |
| [`accounts/fireworks/models/deepseek-v4p1-flash-1017`](../../curation/models/fireworks-ai/accounts-fireworks-models-deepseek-v4p1-flash-1017.toml) | Browser only | — | Documented | 1048576 / shared | Auto | Default high, none / low / high / max, budget, 1–100 | 3 | exact output cap, audio input, video input |
| [`accounts/fireworks/models/deepseek-v4p1-flash-1214`](../../curation/models/fireworks-ai/accounts-fireworks-models-deepseek-v4p1-flash-1214.toml) | Both | — | Documented | 1048576 / shared | Auto | Default high, none / low / high / max, budget, 1–100 | 3 | exact output cap, audio input, video input |
| [`accounts/fireworks/models/glm-5p3`](../../curation/models/fireworks-ai/accounts-fireworks-models-glm-5p3.toml) | Both | — | Documented | 1048576 / shared | Auto | — | 5 | reasoning controls, exact output cap, audio input, video input |
| [`accounts/fireworks/models/glm-5p3-flash`](../../curation/models/fireworks-ai/accounts-fireworks-models-glm-5p3-flash.toml) | Browser only | — | Documented | 1048576 / shared | Auto | Default max, low / max | 3 | exact output cap, audio input |
| [`accounts/fireworks/models/glm-5p4`](../../curation/models/fireworks-ai/accounts-fireworks-models-glm-5p4.toml) | Browser only | — | Documented | 1048576 / shared | Auto | — | 3 | reasoning controls, exact output cap, audio input, video input |
| [`accounts/fireworks/models/gpt-oss-120b`](../../curation/models/fireworks-ai/accounts-fireworks-models-gpt-oss-120b.toml) | Draft only · archived | — | Documented | 131072 / shared | Auto | Always on, Default medium, low / medium / high | Unavailable | exact output cap, streaming declaration, audio input, video input, parallel tools, price observation |
| [`accounts/fireworks/models/hy4p1-flash`](../../curation/models/fireworks-ai/accounts-fireworks-models-hy4p1-flash.toml) | Browser only | — | Documented | 524288 / shared | Auto | — | 2 | reasoning controls, exact output cap, audio input, video input |
| [`accounts/fireworks/models/inkling-2-small`](../../curation/models/fireworks-ai/accounts-fireworks-models-inkling-2-small.toml) | Browser only | — | Documented | 1048576 / shared | Auto | — | 2 | reasoning controls, exact output cap, audio input, video input |
| [`accounts/fireworks/models/kimi-k3p1-pro`](../../curation/models/fireworks-ai/accounts-fireworks-models-kimi-k3p1-pro.toml) | Both | — | Documented | 1048576 / shared | Auto | — | 5 | reasoning controls, exact output cap, audio input, video input |
| [`accounts/fireworks/models/kimi-k3p2-flash`](../../curation/models/fireworks-ai/accounts-fireworks-models-kimi-k3p2-flash.toml) | Browser only | — | Documented | 1M / shared | Auto | toggle | 5 | exact context, exact output cap, audio input, video input |
| [`accounts/fireworks/models/minimax-m3p1-flash`](../../curation/models/fireworks-ai/accounts-fireworks-models-minimax-m3p1-flash.toml) | Browser only | — | Documented | 1048576 / shared | Auto | Always on, low / max | 2 | exact output cap, audio input |
| [`accounts/fireworks/models/minimax-m4`](../../curation/models/fireworks-ai/accounts-fireworks-models-minimax-m4.toml) | Browser only | — | Documented | 1048576 / shared | Auto | — | 2 | reasoning controls, exact output cap, audio input |
| [`accounts/fireworks/models/muse-spark-open`](../../curation/models/fireworks-ai/accounts-fireworks-models-muse-spark-open.toml) | Browser only · check access | — | Documented | 1048576 / shared | Auto | — | 4 | reasoning controls, exact output cap |
| [`accounts/fireworks/models/nemotron-3p5-super-vl`](../../curation/models/fireworks-ai/accounts-fireworks-models-nemotron-3p5-super-vl.toml) | Browser only | — | Documented | 1048576 / shared | Auto | — | 2 | reasoning controls, exact output cap, audio input |

### Google Gemini API (8 of 8 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`gemini-3.1-flash-lite`](../../curation/models/gemini/gemini-3.1-flash-lite.toml) | Both | — | Documented | 1048576 / 65536 | Auto + explicit | Default minimal, minimal / low / medium / high | 1 | — |
| [`gemini-3.5-flash-lite`](../../curation/models/gemini/gemini-3.5-flash-lite.toml) | Both | — | Documented | 1048576 / 65536 | Auto + explicit | Default minimal, minimal / low / medium / high | 1 | — |
| [`gemini-3.6-flash`](../../curation/models/gemini/gemini-3.6-flash.toml) | Both | — | Documented | 1048576 / 65536 | Auto + explicit ≥4096 | Default medium, minimal / low / medium / high | 2 | — |
| [`gemini-3.8-flash`](../../curation/models/gemini/gemini-3.8-flash.toml) | Both | — | Documented | 1048576 / 65536 | Auto + explicit ≥4096 | Default medium, low / medium / high | 2 | — |
| [`gemini-4-carbon`](../../curation/models/gemini/gemini-4-carbon.toml) | Both | — | Documented | 1048576 / 65536 | Auto ≥4096 | Default medium, low / medium / high | 1 | — |
| [`gemini-4-hydrogen`](../../curation/models/gemini/gemini-4-hydrogen.toml) | Both | — | Documented | 1048576 / 65536 | Auto ≥4096 | Default high, low / medium / high / xhigh | 1 | — |
| [`gemini-4-neon`](../../curation/models/gemini/gemini-4-neon.toml) | Both | — | Documented | 1048576 / 65536 | Auto ≥4096 | Default high, low / medium / high / xhigh | 1 | — |
| [`gemini-helium`](../../curation/models/gemini/gemini-helium.toml) | Browser only | — | Documented | 1048576 / shared (default 65536) | Auto ≥4096 | Default high, minimal / low / medium / high / xhigh | 1 | exact output cap |

### Meta Model API (6 of 6 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`muse-ember-1.0`](../../curation/models/meta/muse-ember-1.0.toml) | Both | — | Documented | 1048576 / 524288 | Auto | Default max, minimal / low / medium / high / xhigh / max | 2 | — |
| [`muse-ember-1.1`](../../curation/models/meta/muse-ember-1.1.toml) | Both | — | Documented | 1048576 / 524288 | Auto | Default max, minimal / low / medium / high / xhigh / max | 1 | — |
| [`muse-spark-1.1`](../../curation/models/meta/muse-spark-1.1.toml) | Both | — | Documented | 1048576 / shared | Auto | Default high, minimal / low / medium / high / xhigh | 1 | exact output cap |
| [`muse-spark-1.2`](../../curation/models/meta/muse-spark-1.2.toml) | Both | — | Documented | 1048576 / shared | Auto | Default high, minimal / low / medium / high / xhigh | 1 | exact output cap |
| [`muse-spark-1.3`](../../curation/models/meta/muse-spark-1.3.toml) | Both | — | Documented | 1048576 / 131072 | Auto | Default high, minimal / low / medium / high / xhigh / max | 1 | — |
| [`muse-wonder-1.0`](../../curation/models/meta/muse-wonder-1.0.toml) | Both | — | Documented | 1048576 / shared | Auto | Default max, minimal / low / medium / high / xhigh / max | 1 | exact output cap |

### MiniMax (5 of 5 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`DeepSeek-Flash`](../../curation/models/minimax/deepseek-flash.toml) | Both | — | Documented | 1000000 / 384K | Auto | Default high, none / low / medium / high / xhigh / max, toggle | 2 | exact output cap, structured output, parallel tools |
| [`MiniMax-M3`](../../curation/models/minimax/minimax-m3.toml) | Both | — | Documented | 1000000 / 512K | Auto | Default off, toggle | 2 | exact output cap, structured output, parallel tools |
| [`MiniMax-M3.1-Flash`](../../curation/models/minimax/minimax-m3.1-flash.toml) | Both | — | Documented | 1000000 / 512K | Auto | Always on, Default max, low / medium / high / xhigh / max | 1 | exact output cap, structured output, parallel tools |
| [`MiniMax-M4`](../../curation/models/minimax/minimax-m4.toml) | Both | — | Documented | 1000000 / 256K | Auto | Always on, Default max, low / medium / high / xhigh / max | 1 | exact output cap, structured output |
| [`MiniMax-M4-Highspeed`](../../curation/models/minimax/minimax-m4-highspeed.toml) | Both | — | Documented | 1000000 / 256K | Auto | Always on, Default max, low / medium / high / xhigh / max | 1 | exact output cap, structured output, parallel tools |

### Moonshot AI (Kimi API) (4 of 4 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`kimi-k3`](../../curation/models/moonshotai/kimi-k3.toml) | Both | — | Documented | 1048576 / 1048576 | Auto · TTL 5m, 60m | Always on, Default max, low / high / max | 2 | — |
| [`kimi-k3.1-pro`](../../curation/models/moonshotai/kimi-k3.1-pro.toml) | Both | — | Documented | 1048576 / 1048576 | Auto · TTL 5m, 60m | Always on, Default max, low / high / max | 2 | — |
| [`kimi-k3.1-pro-highspeed`](../../curation/models/moonshotai/kimi-k3.1-pro-highspeed.toml) | Both | — | Documented | 1048576 / 1048576 | Auto · TTL 5m, 60m | Always on, Default max, low / high / max | 2 | video input |
| [`kimi-k3.2-flash`](../../curation/models/moonshotai/kimi-k3.2-flash.toml) | Browser only | — | Documented | 1048576 / 1048576 | Auto · TTL 5m, 60m | Always on, Default max, low / medium / high / xhigh / max | 2 | — |

### NVIDIA NIM (3 of 4 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`nvidia/nemotron-3-super-120b-a12b`](../../curation/models/nvidia/nvidia-nemotron-3-super-120b-a12b.toml) | Draft only · archived | — | — | — / — | — | — | Unavailable | cache activation, reasoning controls, tool support, exact context, no cap or shared constraint, streaming declaration, structured output, image input, audio input, video input, parallel tools, price observation |
| [`nvidia/nemotron-3-ultra-550b-a55b`](../../curation/models/nvidia/nvidia-nemotron-3-ultra-550b-a55b.toml) | Both | — | Unsupported | 1048576 / 32768 | — | Default high, none / medium / high, budget | Developer access | cache activation, price observation |
| [`nvidia/nemotron-3.5-lightning-30b-a3b`](../../curation/models/nvidia/nvidia-nemotron-3.5-lightning-30b-a3b.toml) | Both | — | Unsupported | 1048576 / 32768 | — | budget | Developer access | cache activation, price observation |
| [`nvidia/nemotron-3.5-super-vl-120b-a12b`](../../curation/models/nvidia/nvidia-nemotron-3.5-super-vl-120b-a12b.toml) | Both | — | Documented | 262144 / 131072 | — | Default high, none / low / high | Developer access | cache activation, price observation |

### OpenAI (13 of 13 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`gpt-5.4-mini`](../../curation/models/openai/gpt-5.4-mini.toml) · responses | Both | — | Documented | 400000 / 128000 | Auto | Default none, none / low / medium / high / xhigh | 1 | — |
| [`gpt-5.5`](../../curation/models/openai/gpt-5.5.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto | Default medium, none / low / medium / high / xhigh | 2 | — |
| [`gpt-5.6-luna`](../../curation/models/openai/gpt-5.6-luna.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | Default medium, none / low / medium / high / xhigh / max | 2 | — |
| [`gpt-5.6-sol`](../../curation/models/openai/gpt-5.6-sol.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | Default medium, none / low / medium / high / xhigh / max | 2 | — |
| [`gpt-5.6-terra`](../../curation/models/openai/gpt-5.6-terra.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | Default medium, none / low / medium / high / xhigh / max | 2 | — |
| [`gpt-6-astra`](../../curation/models/openai/gpt-6-astra.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | low / medium / high / xhigh / max | 2 | — |
| [`gpt-6-luna`](../../curation/models/openai/gpt-6-luna.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | Default medium, none / low / medium / high / xhigh / max | 2 | — |
| [`gpt-6-sol`](../../curation/models/openai/gpt-6-sol.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | Default medium, none / low / medium / high / xhigh / max | 2 | — |
| [`gpt-6.1-sol`](../../curation/models/openai/gpt-6.1-sol.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | Default medium, low / medium / high / xhigh / max | 2 | — |
| [`gpt-6.1-terra`](../../curation/models/openai/gpt-6.1-terra.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | Default medium, none / low / medium / high / xhigh / max | 2 | — |
| [`gpt-6.2-astra`](../../curation/models/openai/gpt-6.2-astra.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | low / medium / high / xhigh / max | 2 | — |
| [`gpt-6.2-sol`](../../curation/models/openai/gpt-6.2-sol.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | low / medium / high / xhigh / max | 2 | — |
| [`gpt-6.3-astra`](../../curation/models/openai/gpt-6.3-astra.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | low / medium / high / xhigh / max | 2 | — |

### OpenRouter (31 of 70 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`amazon/ergo-1.0`](../../curation/models/openrouter/amazon-ergo-1.0.toml) | Draft only | — | Reported | 1048576 / 131072 | Auto reported | Always on, Default on, No effort selector | 3 | — |
| [`amazon/nova-2-lite-v1`](../../curation/models/openrouter/amazon-nova-2-lite-v1.toml) | Draft only | — | Reported | 1000000 / 65535 | — | No effort selector | 1 | cache activation, structured output, parallel tools |
| [`anthropic/claude-fable-5.2`](../../curation/models/openrouter/anthropic-claude-fable-5.2.toml) | Draft only | — | Reported | 1000000 / 128000 | Auto + explicit opt-in · TTL 5m, 60m | Always on, Default high, max / xhigh / high / medium / low | 2 | — |
| [`anthropic/claude-haiku-5.5`](../../curation/models/openrouter/anthropic-claude-haiku-5.5.toml) | Draft only | — | Reported | 1000000 / 128000 | Auto + explicit opt-in ≥512 · TTL 5m, 60m | Default medium, max / xhigh / high / medium / low / none | 5 | — |
| [`anthropic/claude-opus-5.5`](../../curation/models/openrouter/anthropic-claude-opus-5.5.toml) | Draft only | — | Reported | 1000000 / 128000 | Auto + explicit opt-in ≥512 · TTL 5m, 60m | Always on, Default high, max / xhigh / high / medium / low | 2 | — |
| [`anthropic/claude-opus-5.6`](../../curation/models/openrouter/anthropic-claude-opus-5.6.toml) | Browser only | — | Reported | 1000000 / 128000 | Auto + explicit opt-in · TTL 5m, 60m | Always on, Default medium, max / xhigh / high / medium / low | 1 | — |
| [`anthropic/claude-sonnet-5.5`](../../curation/models/openrouter/anthropic-claude-sonnet-5.5.toml) | Draft only | — | Reported | 1000000 / 128000 | Auto + explicit opt-in ≥512 · TTL 5m, 60m | Always on, Default high, max / xhigh / high / medium / low | 2 | — |
| [`anthropic/claude-sonnet-5.6`](../../curation/models/openrouter/anthropic-claude-sonnet-5.6.toml) | Browser only | — | Reported | 1000000 / 128000 | Auto + explicit opt-in · TTL 5m, 60m | Always on, Default medium, max / xhigh / high / medium / low | 1 | — |
| [`deepseek/deepseek-v3.2:tee`](../../curation/models/openrouter/deepseek-deepseek-v3.2-tee.toml) | Browser only | — | Reported | 163840 / 65536 | Auto reported | Default off, toggle | 1 | — |
| [`deepseek/deepseek-v4-pro`](../../curation/models/openrouter/deepseek-deepseek-v4-pro.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto reported | Default high, xhigh / high / none | 10 | — |
| [`deepseek/deepseek-v4.1-flash`](../../curation/models/openrouter/deepseek-deepseek-v4.1-flash.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto reported | Default high, max / high / low / none | 5 | — |
| [`deepseek/deepseek-v4.1-flash-1214`](../../curation/models/openrouter/deepseek-deepseek-v4.1-flash-1214.toml) | Both | — | Reported | 1048576 / 393216 | Auto reported | Default high, max / high / low / none | 9 | — |
| [`deepseek/deepseek-v4.1-flash-1214:tee`](../../curation/models/openrouter/deepseek-deepseek-v4.1-flash-1214-tee.toml) | Browser only | — | Reported | 1048576 / 65536 | Auto reported | Default high, max / high / low / none | 2 | — |
| [`google/gemini-4-carbon`](../../curation/models/openrouter/google-gemini-4-carbon.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto + explicit | Always on, Default medium, high / medium / low | 2 | parallel tools |
| [`google/gemini-4-hydrogen`](../../curation/models/openrouter/google-gemini-4-hydrogen.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto + explicit | Always on, Default medium, xhigh / high / medium / low | 2 | parallel tools |
| [`google/gemini-4-neon`](../../curation/models/openrouter/google-gemini-4-neon.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto + explicit | Always on, Default medium, xhigh / high / medium / low | 2 | parallel tools |
| [`google/gemini-helium`](../../curation/models/openrouter/google-gemini-helium.toml) | Browser only | — | Reported | 1048576 / 65536 | Auto + explicit | Always on, Default medium, xhigh / high / medium / low / minimal | 1 | parallel tools |
| [`google/gemma-4-31b-it`](../../curation/models/openrouter/google-gemma-4-31b-it.toml) | Draft only | — | Reported | 262144 / 16384 | 15/21 auto | Default off, No effort selector | 4 | — |
| [`juice/juice-1`](../../curation/models/openrouter/juice-juice-1.toml) | Both | — | — | 32000 / 28800 | — | No parameter listed | 3 | cache activation, tool support, structured output, parallel tools |
| [`meta-llama/llama-4-maverick`](../../curation/models/openrouter/meta-llama-llama-4-maverick.toml) | Draft only | — | Reported | 524288 / 32768 | Auto reported | No parameter listed | 1 | — |
| [`meta/muse-ember-1.1`](../../curation/models/openrouter/meta-muse-ember-1.1.toml) | Browser only | — | Reported | 1048576 / 943718 | Auto reported | Always on, Default max, max / xhigh / high / medium / low / minimal | 1 | parallel tools |
| [`meta/muse-ember-1.1:free`](../../curation/models/openrouter/meta-muse-ember-1.1-free.toml) | Setup only · archived | — | Reported | 1048576 / 524288 | — | max / xhigh / high / medium / low / minimal | 1 | cache activation, streaming declaration, parallel tools |
| [`meta/muse-glimmer-1.5`](../../curation/models/openrouter/meta-muse-glimmer-1.5.toml) | Browser only | — | Reported | 1048576 / 943718 | Auto reported | Always on, Default medium, xhigh / high / medium / low | 1 | — |
| [`meta/muse-glimmer-1.5:tee`](../../curation/models/openrouter/meta-muse-glimmer-1.5-tee.toml) | Browser only | — | Reported | 1048576 / 65536 | Auto reported | Always on, Default medium, xhigh / high / medium / low | 1 | parallel tools |
| [`meta/muse-spark-1.3`](../../curation/models/openrouter/meta-muse-spark-1.3.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto reported | Always on, Default medium, max / xhigh / high / medium / low / minimal | 1 | parallel tools |
| [`meta/muse-wonder`](../../curation/models/openrouter/meta-muse-wonder.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto reported | Always on, Default medium, max / xhigh / high / medium / low / minimal | 1 | parallel tools |
| [`minimax/minimax-m3.1-flash`](../../curation/models/openrouter/minimax-minimax-m3.1-flash.toml) | Draft only | — | Reported | 1048576 / 524288 | Auto reported | Always on, Default max, max / xhigh / high / medium / low | 6 | — |
| [`minimax/minimax-m4`](../../curation/models/openrouter/minimax-minimax-m4.toml) | Draft only | — | Reported | 1048576 / 524288 | Auto reported | Always on, Default max, max / xhigh / high / medium / low | 1 | — |
| [`mistralai/mistral-5-flash`](../../curation/models/openrouter/mistralai-mistral-5-flash.toml) | Browser only | — | Reported | 1048576 / 262144 | Auto reported | Always on, Default high, max / high / low | 3 | — |
| [`mistralai/mistral-5-nano`](../../curation/models/openrouter/mistralai-mistral-5-nano.toml) | Browser only | — | Reported | 1048576 / 262144 | Auto reported | Always on, Default high, max / high / low | 3 | — |
| [`mistralai/mistral-large-4-0`](../../curation/models/openrouter/mistralai-mistral-large-4-0.toml) | Draft only | — | Reported | 1048576 / 262144 | Auto reported | Default high, high / none | 1 | — |
| [`mistralai/mistral-nemo:tee`](../../curation/models/openrouter/mistralai-mistral-nemo-tee.toml) | Browser only | — | Reported | 131072 / 65536 | Auto reported | No parameter listed | 1 | — |
| [`moonshotai/kimi-k3.1-pro`](../../curation/models/openrouter/moonshotai-kimi-k3.1-pro.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto | Default max, max / high / low / none | 4 | — |
| [`moonshotai/kimi-k3.1-pro:tee`](../../curation/models/openrouter/moonshotai-kimi-k3.1-pro-tee.toml) | Browser only | — | Reported | 1048576 / 65535 | Auto reported | Default max, max / high / low / none | 2 | — |
| [`moonshotai/kimi-k3.2-flash`](../../curation/models/openrouter/moonshotai-kimi-k3.2-flash.toml) | Browser only | — | Reported | 1048576 / 943718 | Auto reported | Always on, Default max, max / xhigh / high / medium / low | 1 | — |
| [`moonshotai/kimi-k3:tee`](../../curation/models/openrouter/moonshotai-kimi-k3-tee.toml) | Draft only · archived | — | Reported | 1048576 / 65535 | — | Default max, max / high / low / none | 2 | cache activation, parallel tools |
| [`nex-agi/nex-ic`](../../curation/models/openrouter/nex-agi-nex-ic.toml) | Browser only | — | Reported | 262144 / 235929 | Auto reported | No effort selector | 1 | — |
| [`nvidia/nemotron-3-super-120b-a12b`](../../curation/models/openrouter/nvidia-nemotron-3-super-120b-a12b.toml) | Draft only | — | Reported | 262144 / 16384 | — | Default medium, medium / low / none, budget | 1 | cache activation |
| [`nvidia/nemotron-3.5-lightning`](../../curation/models/openrouter/nvidia-nemotron-3.5-lightning.toml) | Draft only | — | Reported | 262144 / 235929 | Auto reported | No effort selector | 5 | — |
| [`nvidia/nemotron-3.5-super-vl`](../../curation/models/openrouter/nvidia-nemotron-3.5-super-vl.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto reported | No effort selector | 1 | — |
| [`openai/gpt-6-luna`](../../curation/models/openrouter/openai-gpt-6-luna.toml) | Draft only | — | Reported | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | Default medium, max / xhigh / high / medium / low / none | 3 | parallel tools |
| [`openai/gpt-6.1-terra`](../../curation/models/openrouter/openai-gpt-6.1-terra.toml) | Draft only | — | Reported | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | Default medium, max / xhigh / high / medium / low / none | 3 | — |
| [`openai/gpt-6.2-astra`](../../curation/models/openrouter/openai-gpt-6.2-astra.toml) | Draft only | — | Reported | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | Always on, Default medium, max / xhigh / high / medium / low | 3 | parallel tools |
| [`openai/gpt-6.2-sol`](../../curation/models/openrouter/openai-gpt-6.2-sol.toml) | Draft only | — | Reported | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | Always on, Default medium, max / xhigh / high / medium / low | 3 | parallel tools |
| [`openai/gpt-6.3-astra`](../../curation/models/openrouter/openai-gpt-6.3-astra.toml) | Both | — | Reported | 1050000 / 128000 | Auto + explicit ≥1024 · TTL 30m, 720m | Always on, Default medium, max / xhigh / high / medium / low | 2 | parallel tools |
| [`openai/gpt-oss-120b:tee`](../../curation/models/openrouter/openai-gpt-oss-120b-tee.toml) | Browser only | — | Reported | 131072 / 65536 | Auto reported | Always on, Default medium, high / medium / low | 1 | parallel tools |
| [`particle-ai/particle-1:free`](../../curation/models/openrouter/particle-ai-particle-1-free.toml) | Browser only · check access | — | Reported | 1048576 / 943718 | — | Default high, max / xhigh / high / medium / low / minimal / none | 1 | cache activation |
| [`prime-intellect/intellect-4`](../../curation/models/openrouter/prime-intellect-intellect-4.toml) | Browser only | — | Reported | 1048576 / 131072 | Auto reported | Always on, Default max, max / high / low | 1 | — |
| [`prime-intellect/intellect-4:free`](../../curation/models/openrouter/prime-intellect-intellect-4-free.toml) | Browser only | — | Reported | 1048576 / 131072 | — | Always on, Default max, max / high / low | 1 | cache activation |
| [`qwen/qwen3-30b-a3b-instruct-2507:tee`](../../curation/models/openrouter/qwen-qwen3-30b-a3b-instruct-2507-tee.toml) | Browser only | — | Reported | 262144 / 65536 | Auto reported | No parameter listed | 1 | — |
| [`qwen/qwen3-coder-next`](../../curation/models/openrouter/qwen-qwen3-coder-next.toml) | Draft only | — | Reported | 262144 / 235929 | Auto reported | No parameter listed | 1 | — |
| [`qwen/qwen3-coder-next:tee`](../../curation/models/openrouter/qwen-qwen3-coder-next-tee.toml) | Browser only | — | Reported | 262144 / 65536 | Auto reported | No parameter listed | 1 | — |
| [`qwen/qwen3-vl-30b-a3b-instruct:tee`](../../curation/models/openrouter/qwen-qwen3-vl-30b-a3b-instruct-tee.toml) | Browser only | — | Reported | 262144 / 16384 | Auto reported | No parameter listed | 1 | — |
| [`qwen/qwen3.8-flash`](../../curation/models/openrouter/qwen-qwen3.8-flash.toml) | Draft only | — | Reported | 1000000 / 131072 | — | Default on, budget, No effort selector | 2 | cache activation |
| [`qwen/qwen3.8-flash-next`](../../curation/models/openrouter/qwen-qwen3.8-flash-next.toml) | Setup only · archived | — | — | 262144 / 32768 | — | Reported | 1 | cache activation, reasoning controls, tool support, streaming declaration, audio input, parallel tools |
| [`qwen/qwen4-35b-a3b`](../../curation/models/openrouter/qwen-qwen4-35b-a3b.toml) | Both | — | Reported | 1048576 / 65536 | 17/19 auto | Default high, xhigh / high / low / none | 4 | — |
| [`qwen/qwen4-max`](../../curation/models/openrouter/qwen-qwen4-max.toml) | Draft only | — | Reported | 1000000 / 131072 | — | Default high, xhigh / high / low / none | 1 | cache activation |
| [`subquadratic/subq-savant-1.5`](../../curation/models/openrouter/subquadratic-subq-savant-1.5.toml) | Browser only | — | Reported | 4194304 / 32768 | Auto reported | Always on, Default high, max / xhigh / high / medium / low / minimal | 1 | — |
| [`tencent/hy4`](../../curation/models/openrouter/tencent-hy4.toml) | Draft only | — | Reported | 1048576 / 65536 | Auto reported | Default high, high / low / none | 2 | — |
| [`tencent/hy4.1-flash`](../../curation/models/openrouter/tencent-hy4.1-flash.toml) | Browser only | — | Reported | 1048576 / 65536 | Auto reported | Default high, high / none | 1 | — |
| [`tencent/hy4.1-flash:tee`](../../curation/models/openrouter/tencent-hy4.1-flash-tee.toml) | Browser only | — | Reported | 1048576 / 65536 | Auto reported | Default high, high / none | 1 | parallel tools |
| [`thinkingmachines/inkling-2-small:tee`](../../curation/models/openrouter/thinkingmachines-inkling-2-small-tee.toml) | Browser only | — | Reported | 524288 / 471859 | Auto reported | Always on, Default high, max / high / medium / low / minimal | 1 | — |
| [`x-ai/grok-4.7`](../../curation/models/openrouter/x-ai-grok-4.7.toml) | Draft only | — | Reported | 500000 / 450000 | Auto | Always on, Default high, xhigh / high / medium / low | 3 | — |
| [`xiaomi/mimo-v2.6-flash`](../../curation/models/openrouter/xiaomi-mimo-v2.6-flash.toml) | Draft only | — | Reported | 1048576 / 131072 | Auto reported | No effort selector | 1 | — |
| [`xiaomi/mimo-v2.6-pro`](../../curation/models/openrouter/xiaomi-mimo-v2.6-pro.toml) | Draft only | — | Reported | 1048576 / 131072 | Auto reported | No effort selector | 1 | — |
| [`z-ai/glm-5.3`](../../curation/models/openrouter/z-ai-glm-5.3.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto | Always on, Default max, max / high / low | 4 | — |
| [`z-ai/glm-5.3-flash`](../../curation/models/openrouter/z-ai-glm-5.3-flash.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto reported | Always on, Default max, max / high / low | 6 | — |
| [`z-ai/glm-5.3:tee`](../../curation/models/openrouter/z-ai-glm-5.3-tee.toml) | Browser only | — | Reported | 1048576 / 943718 | Auto reported | Always on, Default max, max / high / low | 1 | — |
| [`z-ai/glm-5.4`](../../curation/models/openrouter/z-ai-glm-5.4.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto | Always on, Default max, max / high / low | 1 | — |
| [`z-ai/glm-5.4:tee`](../../curation/models/openrouter/z-ai-glm-5.4-tee.toml) | Browser only | — | Reported | 262144 / 131072 | Auto reported | Always on, Default max, max / high / low | 1 | — |

#### OpenRouter endpoint coverage

All figures describe the review snapshot. Counts refer to active endpoints. The context range spans the smallest and largest windows those endpoints list.

| Endpoint inventory | Active | Tools | Parallel tools | Structured output | Implicit cache | Context range |
|---|---:|---:|---:|---:|---:|---:|
| [`amazon/ergo-1.0`](https://openrouter.ai/api/v1/models/amazon/ergo-1.0/endpoints) | 9 | 9 | 7 | 9 | 9 | 1048568–1048576 |
| [`amazon/nova-2-lite-v1`](https://openrouter.ai/api/v1/models/amazon/nova-2-lite-v1/endpoints) | 1 | 1 | 0 | 0 | 0 | 1000000 |
| [`anthropic/claude-fable-5.2`](https://openrouter.ai/api/v1/models/anthropic/claude-fable-5.2/endpoints) | 4 | 4 | 1 | 4 | 0 | 1000000 |
| [`anthropic/claude-haiku-5.5`](https://openrouter.ai/api/v1/models/anthropic/claude-haiku-5.5/endpoints) | 5 | 5 | 1 | 3 | 0 | 1000000 |
| [`anthropic/claude-opus-5.5`](https://openrouter.ai/api/v1/models/anthropic/claude-opus-5.5/endpoints) | 6 | 6 | 1 | 5 | 0 | 1000000 |
| [`anthropic/claude-opus-5.6`](https://openrouter.ai/api/v1/models/anthropic/claude-opus-5.6/endpoints) | 4 | 4 | 1 | 4 | 0 | 1000000 |
| [`anthropic/claude-sonnet-5.5`](https://openrouter.ai/api/v1/models/anthropic/claude-sonnet-5.5/endpoints) | 5 | 5 | 1 | 3 | 0 | 1000000 |
| [`anthropic/claude-sonnet-5.6`](https://openrouter.ai/api/v1/models/anthropic/claude-sonnet-5.6/endpoints) | 5 | 5 | 1 | 3 | 0 | 1000000 |
| [`deepseek/deepseek-v3.2:tee`](https://openrouter.ai/api/v1/models/deepseek/deepseek-v3.2:tee/endpoints) | 1 | 1 | 1 | 1 | 1 | 163840 |
| [`deepseek/deepseek-v4-pro`](https://openrouter.ai/api/v1/models/deepseek/deepseek-v4-pro/endpoints) | 9 | 9 | 6 | 7 | 9 | 1000000–1048576 |
| [`deepseek/deepseek-v4.1-flash`](https://openrouter.ai/api/v1/models/deepseek/deepseek-v4.1-flash/endpoints) | 30 | 30 | 27 | 28 | 30 | 1000000–1048576 |
| [`deepseek/deepseek-v4.1-flash-1214`](https://openrouter.ai/api/v1/models/deepseek/deepseek-v4.1-flash-1214/endpoints) | 71 | 71 | 64 | 68 | 71 | 1000000–1048576 |
| [`deepseek/deepseek-v4.1-flash-1214:tee`](https://openrouter.ai/api/v1/models/deepseek/deepseek-v4.1-flash-1214:tee/endpoints) | 3 | 3 | 3 | 3 | 3 | 1048576 |
| [`google/gemini-4-carbon`](https://openrouter.ai/api/v1/models/google/gemini-4-carbon/endpoints) | 5 | 5 | 0 | 5 | 5 | 1048576 |
| [`google/gemini-4-hydrogen`](https://openrouter.ai/api/v1/models/google/gemini-4-hydrogen/endpoints) | 5 | 5 | 0 | 5 | 5 | 1048576 |
| [`google/gemini-4-neon`](https://openrouter.ai/api/v1/models/google/gemini-4-neon/endpoints) | 5 | 5 | 0 | 5 | 5 | 1048576 |
| [`google/gemini-helium`](https://openrouter.ai/api/v1/models/google/gemini-helium/endpoints) | 5 | 5 | 0 | 5 | 5 | 1048576 |
| [`google/gemma-4-31b-it`](https://openrouter.ai/api/v1/models/google/gemma-4-31b-it/endpoints) | 21 | 19 | 14 | 20 | 15 | 131072–262144 |
| [`juice/juice-1`](https://openrouter.ai/api/v1/models/juice/juice-1/endpoints) | 1 | 0 | 0 | 0 | 0 | 32000 |
| [`meta-llama/llama-4-maverick`](https://openrouter.ai/api/v1/models/meta-llama/llama-4-maverick/endpoints) | 1 | 1 | 1 | 1 | 1 | 524288 |
| [`meta/muse-ember-1.1`](https://openrouter.ai/api/v1/models/meta/muse-ember-1.1/endpoints) | 2 | 2 | 0 | 2 | 2 | 1048576 |
| [`meta/muse-glimmer-1.5`](https://openrouter.ai/api/v1/models/meta/muse-glimmer-1.5/endpoints) | 6 | 6 | 6 | 6 | 6 | 524288–1048576 |
| [`meta/muse-glimmer-1.5:tee`](https://openrouter.ai/api/v1/models/meta/muse-glimmer-1.5:tee/endpoints) | 1 | 1 | 0 | 1 | 1 | 1048576 |
| [`meta/muse-spark-1.3`](https://openrouter.ai/api/v1/models/meta/muse-spark-1.3/endpoints) | 2 | 2 | 0 | 2 | 2 | 1048576 |
| [`meta/muse-wonder`](https://openrouter.ai/api/v1/models/meta/muse-wonder/endpoints) | 3 | 3 | 0 | 3 | 3 | 1048576 |
| [`minimax/minimax-m3.1-flash`](https://openrouter.ai/api/v1/models/minimax/minimax-m3.1-flash/endpoints) | 10 | 10 | 8 | 8 | 10 | 1000000–1048576 |
| [`minimax/minimax-m4`](https://openrouter.ai/api/v1/models/minimax/minimax-m4/endpoints) | 3 | 3 | 1 | 2 | 3 | 1000000–1048576 |
| [`mistralai/mistral-5-flash`](https://openrouter.ai/api/v1/models/mistralai/mistral-5-flash/endpoints) | 2 | 2 | 2 | 2 | 2 | 1048576 |
| [`mistralai/mistral-5-nano`](https://openrouter.ai/api/v1/models/mistralai/mistral-5-nano/endpoints) | 2 | 2 | 2 | 2 | 2 | 1048576 |
| [`mistralai/mistral-large-4-0`](https://openrouter.ai/api/v1/models/mistralai/mistral-large-4-0/endpoints) | 1 | 1 | 1 | 1 | 1 | 1048576 |
| [`mistralai/mistral-nemo:tee`](https://openrouter.ai/api/v1/models/mistralai/mistral-nemo:tee/endpoints) | 1 | 1 | 1 | 1 | 1 | 131072 |
| [`moonshotai/kimi-k3.1-pro`](https://openrouter.ai/api/v1/models/moonshotai/kimi-k3.1-pro/endpoints) | 45 | 45 | 32 | 42 | 43 | 262144–1048576 |
| [`moonshotai/kimi-k3.1-pro:tee`](https://openrouter.ai/api/v1/models/moonshotai/kimi-k3.1-pro:tee/endpoints) | 2 | 2 | 2 | 2 | 2 | 1048576 |
| [`moonshotai/kimi-k3.2-flash`](https://openrouter.ai/api/v1/models/moonshotai/kimi-k3.2-flash/endpoints) | 4 | 4 | 3 | 4 | 4 | 1048576 |
| [`nex-agi/nex-ic`](https://openrouter.ai/api/v1/models/nex-agi/nex-ic/endpoints) | 1 | 1 | 1 | 1 | 1 | 262144 |
| [`nvidia/nemotron-3-super-120b-a12b`](https://openrouter.ai/api/v1/models/nvidia/nemotron-3-super-120b-a12b/endpoints) | 3 | 3 | 1 | 3 | 0 | 262144 |
| [`nvidia/nemotron-3.5-lightning`](https://openrouter.ai/api/v1/models/nvidia/nemotron-3.5-lightning/endpoints) | 5 | 5 | 4 | 5 | 5 | 262144 |
| [`nvidia/nemotron-3.5-super-vl`](https://openrouter.ai/api/v1/models/nvidia/nemotron-3.5-super-vl/endpoints) | 10 | 10 | 10 | 9 | 10 | 262144–1048576 |
| [`openai/gpt-6-luna`](https://openrouter.ai/api/v1/models/openai/gpt-6-luna/endpoints) | 6 | 6 | 0 | 6 | 0 | 1050000 |
| [`openai/gpt-6.1-terra`](https://openrouter.ai/api/v1/models/openai/gpt-6.1-terra/endpoints) | 5 | 5 | 1 | 5 | 0 | 1050000 |
| [`openai/gpt-6.2-astra`](https://openrouter.ai/api/v1/models/openai/gpt-6.2-astra/endpoints) | 6 | 6 | 0 | 6 | 0 | 1050000 |
| [`openai/gpt-6.2-sol`](https://openrouter.ai/api/v1/models/openai/gpt-6.2-sol/endpoints) | 6 | 6 | 0 | 5 | 0 | 1050000 |
| [`openai/gpt-6.3-astra`](https://openrouter.ai/api/v1/models/openai/gpt-6.3-astra/endpoints) | 5 | 5 | 0 | 5 | 0 | 1050000 |
| [`openai/gpt-oss-120b:tee`](https://openrouter.ai/api/v1/models/openai/gpt-oss-120b:tee/endpoints) | 1 | 1 | 0 | 1 | 1 | 131072 |
| [`particle-ai/particle-1:free`](https://openrouter.ai/api/v1/models/particle-ai/particle-1:free/endpoints) | 1 | 1 | 1 | 1 | 0 | 1048576 |
| [`prime-intellect/intellect-4`](https://openrouter.ai/api/v1/models/prime-intellect/intellect-4/endpoints) | 1 | 1 | 1 | 1 | 1 | 1048576 |
| [`prime-intellect/intellect-4:free`](https://openrouter.ai/api/v1/models/prime-intellect/intellect-4:free/endpoints) | 1 | 1 | 1 | 1 | 0 | 1048576 |
| [`qwen/qwen3-30b-a3b-instruct-2507:tee`](https://openrouter.ai/api/v1/models/qwen/qwen3-30b-a3b-instruct-2507:tee/endpoints) | 1 | 1 | 1 | 1 | 1 | 262144 |
| [`qwen/qwen3-coder-next`](https://openrouter.ai/api/v1/models/qwen/qwen3-coder-next/endpoints) | 2 | 2 | 2 | 2 | 2 | 262144 |
| [`qwen/qwen3-coder-next:tee`](https://openrouter.ai/api/v1/models/qwen/qwen3-coder-next:tee/endpoints) | 1 | 1 | 1 | 1 | 1 | 262144 |
| [`qwen/qwen3-vl-30b-a3b-instruct:tee`](https://openrouter.ai/api/v1/models/qwen/qwen3-vl-30b-a3b-instruct:tee/endpoints) | 1 | 1 | 1 | 1 | 1 | 262144 |
| [`qwen/qwen3.8-flash`](https://openrouter.ai/api/v1/models/qwen/qwen3.8-flash/endpoints) | 2 | 2 | 2 | 2 | 0 | 1000000 |
| [`qwen/qwen4-35b-a3b`](https://openrouter.ai/api/v1/models/qwen/qwen4-35b-a3b/endpoints) | 19 | 19 | 18 | 19 | 17 | 262144–1048576 |
| [`qwen/qwen4-max`](https://openrouter.ai/api/v1/models/qwen/qwen4-max/endpoints) | 2 | 2 | 2 | 2 | 0 | 1000000 |
| [`subquadratic/subq-savant-1.5`](https://openrouter.ai/api/v1/models/subquadratic/subq-savant-1.5/endpoints) | 1 | 1 | 1 | 1 | 1 | 4194304 |
| [`tencent/hy4`](https://openrouter.ai/api/v1/models/tencent/hy4/endpoints) | 4 | 4 | 1 | 4 | 4 | 1048576 |
| [`tencent/hy4.1-flash`](https://openrouter.ai/api/v1/models/tencent/hy4.1-flash/endpoints) | 5 | 5 | 3 | 5 | 5 | 262144–1048576 |
| [`tencent/hy4.1-flash:tee`](https://openrouter.ai/api/v1/models/tencent/hy4.1-flash:tee/endpoints) | 1 | 1 | 0 | 1 | 1 | 1048576 |
| [`thinkingmachines/inkling-2-small:tee`](https://openrouter.ai/api/v1/models/thinkingmachines/inkling-2-small:tee/endpoints) | 1 | 1 | 1 | 1 | 1 | 524288 |
| [`x-ai/grok-4.7`](https://openrouter.ai/api/v1/models/x-ai/grok-4.7/endpoints) | 6 | 6 | 2 | 6 | 4 | 500000 |
| [`xiaomi/mimo-v2.6-flash`](https://openrouter.ai/api/v1/models/xiaomi/mimo-v2.6-flash/endpoints) | 3 | 3 | 1 | 3 | 3 | 1000000–1048576 |
| [`xiaomi/mimo-v2.6-pro`](https://openrouter.ai/api/v1/models/xiaomi/mimo-v2.6-pro/endpoints) | 4 | 4 | 4 | 4 | 4 | 524288–1048576 |
| [`z-ai/glm-5.3`](https://openrouter.ai/api/v1/models/z-ai/glm-5.3/endpoints) | 45 | 45 | 37 | 37 | 44 | 1000000–1048576 |
| [`z-ai/glm-5.3-flash`](https://openrouter.ai/api/v1/models/z-ai/glm-5.3-flash/endpoints) | 46 | 46 | 40 | 45 | 46 | 524288–1048576 |
| [`z-ai/glm-5.3:tee`](https://openrouter.ai/api/v1/models/z-ai/glm-5.3:tee/endpoints) | 1 | 1 | 1 | 1 | 1 | 1048576 |
| [`z-ai/glm-5.4`](https://openrouter.ai/api/v1/models/z-ai/glm-5.4/endpoints) | 27 | 27 | 24 | 26 | 25 | 262144–1048576 |
| [`z-ai/glm-5.4:tee`](https://openrouter.ai/api/v1/models/z-ai/glm-5.4:tee/endpoints) | 1 | 1 | 1 | 1 | 1 | 262144 |

### SubQ (1 of 2 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`subq-savant-1.4`](../../curation/models/subq/subq-savant-1.4.toml) | Both | — | Documented | 4000000 / shared | Auto | Always on, Default high, low / high / max | 8 | exact output cap |
| [`subq-savant-1.5`](../../curation/models/subq/subq-savant-1.5.toml) | Draft only · check access | — | Documented | 4000000 / shared | Auto | Always on, Default high, low / high / max | 4 | exact output cap |

### Tencent Cloud TokenHub (Singapore) (5 of 5 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`deepseek-v4.1-flash-1214`](../../curation/models/tencent-tokenhub/deepseek-v4.1-flash-1214.toml) | Browser only | — | Documented | 1M / 384K | — | none / low / high / max, toggle | 2 | cache activation, exact context, exact output cap, audio input, video input, parallel tools |
| [`deepseek/deepseek-flash`](../../curation/models/tencent-tokenhub/deepseek-deepseek-flash.toml) | Both | — | Documented | 1M / 384K | — | none / low / high / max, toggle | 2 | cache activation, exact context, exact output cap, audio input, video input, parallel tools |
| [`hy4`](../../curation/models/tencent-tokenhub/hy4.toml) | Both | — | Documented | 1024K / 64K | Auto | high / no_think, toggle | 2 | exact context, exact output cap, audio input, video input, parallel tools |
| [`hy4-flash`](../../curation/models/tencent-tokenhub/hy4-flash.toml) | Both | — | Documented | 1024K / 64K | Auto | high / no_think, toggle | 1 | exact context, exact output cap, audio input, video input, parallel tools |
| [`minimax-m4-highspeed`](../../curation/models/tencent-tokenhub/minimax-m4-highspeed.toml) | Both | — | Documented | 1M / 256K | — | No effort selector | 1 | cache activation, exact context, exact output cap, structured output, audio input, parallel tools |

### Together AI (15 of 17 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`MiniMaxAI/MiniMax-M3.1-Flash`](../../curation/models/togetherai/minimaxai-minimax-m3.1-flash.toml) | Both | — | Documented | 1048576 / shared | Auto | Default on, low / medium / high / xhigh / max, toggle | 1 | exact output cap, parallel tools |
| [`Qwen/Qwen3.8-Flash`](../../curation/models/togetherai/qwen-qwen3.8-flash.toml) | Setup only · archived | — | Documented | 1000000 / shared | Auto | low / medium / xhigh | 1 | exact output cap, audio input, video input, parallel tools |
| [`Qwen/Qwen4-Max`](../../curation/models/togetherai/qwen-qwen4-max.toml) | Setup only · archived | — | Documented | 1000000 / shared | Auto | Default on | 1 | reasoning controls, exact output cap, audio input, video input, parallel tools |
| [`deepseek-ai/DeepSeek-V4.1-Flash`](../../curation/models/togetherai/deepseek-ai-deepseek-v4.1-flash.toml) | Both | — | Documented | 1000000 / shared | Auto | 1–100 | 1 | exact output cap, parallel tools |
| [`deepseek-ai/DeepSeek-V4.1-Flash-1017-spot`](../../curation/models/togetherai/deepseek-ai-deepseek-v4.1-flash-1017-spot.toml) | Both | — | Documented | 1000000 / shared | Auto | — | 1 | reasoning controls, exact output cap, image input, audio input, video input, parallel tools |
| [`deepseek-ai/DeepSeek-V4.1-Flash-1214`](../../curation/models/togetherai/deepseek-ai-deepseek-v4.1-flash-1214.toml) | Browser only | — | Documented | 1000000 / shared | Auto | Default on, low / high / max, toggle, 1–100 | 1 | exact output cap |
| [`deepseek-ai/DeepSeek-V4.1-Flash-1214-fast`](../../curation/models/togetherai/deepseek-ai-deepseek-v4.1-flash-1214-fast.toml) | Browser only | — | Documented | 1000000 / shared | Auto | — | 1 | reasoning controls, exact output cap, image input, audio input, video input, parallel tools |
| [`deepseek-ai/DeepSeek-V4.1-Flash-1214-spot`](../../curation/models/togetherai/deepseek-ai-deepseek-v4.1-flash-1214-spot.toml) | Browser only | — | — | 1048576 / shared | Auto | — | 2 | reasoning controls, tool support, exact output cap, structured output, image input, audio input, video input, parallel tools |
| [`meta-models/Muse-Glimmer-30B`](../../curation/models/togetherai/meta-models-muse-glimmer-30b.toml) | Both | — | Documented | 131072 / 32768 | Auto | Reported | 1 | reasoning controls, parallel tools |
| [`meta-models/Muse-Spark-Open-816B-A42B`](../../curation/models/togetherai/meta-models-muse-spark-open-816b-a42b.toml) | Both | — | Documented | 1048576 / shared | Auto | Reported | 1 | reasoning controls, exact output cap, parallel tools |
| [`moonshotai/Kimi-K3`](../../curation/models/togetherai/moonshotai-kimi-k3.toml) | Both | — | Documented | 1048576 / shared | Auto | Default max, low / medium / high / max, toggle | 1 | exact output cap, parallel tools |
| [`moonshotai/Kimi-K3.1-Pro`](../../curation/models/togetherai/moonshotai-kimi-k3.1-pro.toml) | Both | — | Documented | 1048576 / shared | Auto | Default on | 1 | reasoning controls, exact output cap, parallel tools |
| [`nvidia/NVIDIA-Nemotron-3.5-Super-VL`](../../curation/models/togetherai/nvidia-nvidia-nemotron-3.5-super-vl.toml) | Both | — | Documented | 262144 / shared | Auto | — | 1 | reasoning controls, exact output cap, parallel tools |
| [`tencent/Hy4`](../../curation/models/togetherai/tencent-hy4.toml) | Both | — | Documented | 1048576 / shared | Auto | Default on, toggle | 1 | exact output cap, parallel tools |
| [`thinkingmachines/Inkling-2-Small`](../../curation/models/togetherai/thinkingmachines-inkling-2-small.toml) | Both | — | Documented | 1048576 / shared | Auto | effort forwarded | 1 | exact output cap, parallel tools |
| [`zai-org/GLM-5.3`](../../curation/models/togetherai/zai-org-glm-5.3.toml) | Both | — | Documented | 1048575 / shared | Auto | Default on, low / medium / high / max | 1 | exact output cap, parallel tools |
| [`zai-org/GLM-5.3-Flash`](../../curation/models/togetherai/zai-org-glm-5.3-flash.toml) | Both | — | Documented | 1048575 / shared | Auto | low / high / max | 1 | exact output cap, parallel tools |

### xAI (Grok API) (6 of 7 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`grok-4.20-0309-non-reasoning`](../../curation/models/xai/grok-4.20-0309-non-reasoning.toml) | Both | — | Documented | 1000000 / default 128000 visible | Auto | Unsupported | 4 | no cap or shared constraint |
| [`grok-4.20-0309-reasoning`](../../curation/models/xai/grok-4.20-0309-reasoning.toml) | Both | — | Documented | 1000000 / default 128000 visible | Auto | No effort selector | 4 | no cap or shared constraint |
| [`grok-4.3`](../../curation/models/xai/grok-4.3.toml) | Both | — | Documented | 1000000 / default 128000 visible | Auto | Default low, none / low / medium / high / xhigh | 4 | no cap or shared constraint |
| [`grok-4.5`](../../curation/models/xai/grok-4.5.toml) | Both | — | Documented | 500000 / default 128000 visible | Auto | Default high, low / medium / high / xhigh | 4 | no cap or shared constraint |
| [`grok-4.6`](../../curation/models/xai/grok-4.6.toml) | Both | — | Documented | 500000 / default 128000 visible | Auto | Default high, low / medium / high / xhigh | 4 | no cap or shared constraint |
| [`grok-4.7`](../../curation/models/xai/grok-4.7.toml) | Both | — | Documented | 500000 / default 128000 visible | Auto | Default high, low / medium / high / xhigh | 4 | no cap or shared constraint |
| [`grok-5-beta`](../../curation/models/xai/grok-5-beta.toml) | Draft only · check access | — | Documented | 576000 / shared (default 128000) | Auto | Default medium, low / medium / high / max | 4 | exact output cap |

### Xiaomi MiMo (3 of 3 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`mimo-v2.6-flash`](../../curation/models/xiaomi/mimo-v2.6-flash.toml) | Both | — | Documented | 1048576 / 131072 | Prefix hits | Default on, toggle | 2 | cache activation, parallel tools |
| [`mimo-v2.6-pro`](../../curation/models/xiaomi/mimo-v2.6-pro.toml) | Both | — | Documented | 1048576 / 131072 | Prefix hits, implicit example | Default on, toggle | 2 | cache activation |
| [`mimo-v2.6-pro-ultraspeed`](../../curation/models/xiaomi/mimo-v2.6-pro-ultraspeed.toml) | Both | — | Documented | 1048576 / 131072 | Prefix hits | Default on, toggle | 2 | cache activation, parallel tools |

### Z.AI (5 of 5 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`glm-5.3`](../../curation/models/zai/glm-5.3.toml) | Both | — | Documented | 1M / 131072 | Auto | Always on, Default max, low / high / max | 1 | exact context, parallel tools |
| [`glm-5.3-flash`](../../curation/models/zai/glm-5.3-flash.toml) | Both | — | Documented | 1M / 131072 | Auto | Always on, Default max, low / high / max | 1 | exact context, parallel tools |
| [`glm-5.3-flashx`](../../curation/models/zai/glm-5.3-flashx.toml) | Both | — | Documented | 1M / 131072 | Auto | low / high / max | 1 | exact context, parallel tools |
| [`glm-5.3-flashx-legal`](../../curation/models/zai/glm-5.3-flashx-legal.toml) | Browser only | — | Documented | 1M / 131072 | Auto | low / high / max | 1 | exact context, parallel tools |
| [`glm-5.4`](../../curation/models/zai/glm-5.4.toml) | Both | — | Documented | 1M / 131072 | Auto | Always on, Default max, low / high / max | 1 | exact context, parallel tools |

## Request guidance

The notes below are grouped by the request setting and source. Each model
record links its own evidence. The browser keeps notes separate from capabilities.
A provider can change its serving configuration after this review. Archived OpenRouter links point to the original evidence records when the live endpoints have been removed.

| Provider | Field | Routes | Guidance | Source |
|---|---|---:|---|---|
| alibaba | Access | `qwen4-35b-a3b` | Select the Singapore Token Plan endpoint with a Personal or Team key. A standard Model Studio key uses a different endpoint. | [Source](https://www.alibabacloud.com/help/en/model-studio/qwen-code) |
| amazon-bedrock | Access | `us.zai.glm-5.4` | AWS limits GLM 5.4 to eligible customers. Confirm access with your AWS account team before choosing this profile. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-zai-glm-5-4.md) |
| amazon-bedrock | Access | `us.anthropic.claude-fable-5-2` | Bedrock requires aws_review for Fable 5.2 and retains inputs and outputs for abuse detection. Confirm the account retention policy before sending data. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-fable-5-2.md) |
| amazon-bedrock | Access | `us.anthropic.claude-opus-5-6` | Bedrock requires aws_review retention for Opus 5.6. Only accounts approved for zero data retention on this model may also use none or default. Check the account policy before sending data. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-opus-5-6.md) |
| amazon-bedrock | Access | 2 routes | Existing Bedrock customers only. AWS blocks new adoption of legacy models. Confirm access before use and migrate before 2027-03-30. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle-legacy.md) |
| amazon-bedrock | Access | `us.zai.glm-5.3` | Existing Bedrock customers only. AWS blocks new adoption of legacy models. Existing customers can lose access after 15 days of inactivity. AWS also restricts this model to eligible accounts. Confirm access before use and migrate before 2027-01-30. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle.md) |
| amazon-bedrock | Access | `us.moonshotai.kimi-k3` | Existing Bedrock customers only. AWS blocks new adoption of legacy models. Existing customers can lose access after 15 days of inactivity. Confirm access before use and migrate before 2027-01-30. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle.md) |
| amazon-bedrock | Cache | 8 routes | AWS omits this ID from its explicit checkpoint table. Leave out cache checkpoints and do not assume an automatic discount. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.md) |
| amazon-bedrock | Reasoning | `deepseek.v3.2` | The Runtime model card gives no thinking switch or effort levels. Omit reasoning_effort and thinking on the initial chat request. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-deepseek-deepseek-v3-2.html) |
| amazon-bedrock | Reasoning | `minimax.minimax-m2.5` | The Runtime model card gives no thinking switch or effort levels. Omit reasoning_effort and thinking on the initial chat request. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-minimax-minimax-m2-5.html) |
| amazon-bedrock | Reasoning | `mistral.devstral-2-123b` | The Runtime model card gives no thinking switch or effort levels. Omit reasoning_effort and thinking on the initial chat request. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-mistral-ai-devstral-2-123b.html) |
| amazon-bedrock | Reasoning | `mistral.mistral-large-3-675b-instruct` | The Runtime model card gives no thinking switch or effort levels. Omit reasoning_effort and thinking on the initial chat request. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-mistral-ai-mistral-large-3.html) |
| amazon-bedrock | JSON Schema | `us.openai.gpt-5.6-terra` | For JSON Schema on Bedrock Runtime, use a non-streaming Responses request. The model card documents this combination. Use plain text when streaming. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-56-terra.html) |
| amazon-bedrock | JSON Schema | 2 routes | For JSON Schema on Bedrock Runtime, use a non-streaming Responses request. The model card documents this combination. Use plain text when streaming. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-1-terra.md) |
| amazon-bedrock | JSON Schema | 2 routes | For JSON Schema on Bedrock Runtime, use a non-streaming Responses request. The model card documents this combination. Use plain text when streaming. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-2-astra.md) |
| amazon-bedrock | JSON Schema | 2 routes | For JSON Schema on Bedrock Runtime, use a non-streaming Responses request. The model card documents this combination. Use plain text when streaming. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-3-astra.html) |
| amazon-bedrock | JSON Schema | `us.openai.gpt-6-astra` | For JSON Schema on Bedrock Runtime, use a non-streaming Responses request. The model card documents this combination. Use plain text when streaming. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-astra.html) |
| amazon-bedrock | JSON Schema | `us.openai.gpt-6-luna` | For JSON Schema on Bedrock Runtime, use a non-streaming Responses request. The model card documents this combination. Use plain text when streaming. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-luna.html) |
| amazon-bedrock | JSON Schema | `us.openai.gpt-6-sol` | For JSON Schema on Bedrock Runtime, use a non-streaming Responses request. The model card documents this combination. Use plain text when streaming. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-sol.html) |
| amazon-bedrock | Tools | `deepseek.v3.2` | AWS lists client-side tools for Mantle. This route uses Bedrock Runtime. Check Runtime tool support separately before sending function definitions. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-deepseek-deepseek-v3-2.html) |
| amazon-bedrock | Tools | `minimax.minimax-m2.5` | AWS lists client-side tools for Mantle. This route uses Bedrock Runtime. Check Runtime tool support separately before sending function definitions. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-minimax-minimax-m2-5.html) |
| amazon-bedrock | Tools | `mistral.devstral-2-123b` | AWS lists client-side tools for Mantle. This route uses Bedrock Runtime. Check Runtime tool support separately before sending function definitions. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-mistral-ai-devstral-2-123b.html) |
| amazon-bedrock | Tools | `mistral.mistral-large-3-675b-instruct` | AWS lists client-side tools for Mantle. This route uses Bedrock Runtime. Check Runtime tool support separately before sending function definitions. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-mistral-ai-mistral-large-3.html) |
| amazon-bedrock | Tools | `nvidia.nemotron-super-3-120b` | AWS lists client-side tools for Mantle. This route uses Bedrock Runtime. Check Runtime tool support separately before sending function definitions. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-nvidia-nemotron-super-3-120b.html) |
| amazon-bedrock | Tools | `openai.gpt-oss-120b-1:0` | AWS lists client-side tools for Mantle. This route uses Bedrock Runtime. Check Runtime tool support separately before sending function definitions. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-oss-120b.html) |
| amazon-bedrock | Tools | `openai.gpt-oss-20b-1:0` | AWS lists client-side tools for Mantle. This route uses Bedrock Runtime. Check Runtime tool support separately before sending function definitions. | [Source](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-oss-20b.html) |
| anthropic | Access | 3 routes | Fable requires 30-day retention unless your organization qualifies for zero data retention on this model. Legacy zero-retention accounts need express authorization from Anthropic. | [Source](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention) |
| anthropic | Access | `claude-opus-5-6` | Opus 5.6 requires 30-day data retention unless your organization qualifies for zero data retention on this model. Check eligibility before use. Incompatible settings return HTTP 400. | [Source](https://platform.claude.com/docs/en/models/opus-5-6/overview) |
| deepinfra | Archived | `inclusionAI/Ling-3.2-flash` | DeepInfra schedules this model for removal on January 4, 2027. It still accepts requests at review time. Select inclusionAI/Ling-3.3-flash explicitly for new sessions. | [Source](https://api.deepinfra.com/models/inclusionAI/Ling-3.2-flash) |
| deepinfra | Cache | `salesforce-sovereign-intelligence/SOV-Omni-1-Mini` | DeepInfra gives no cached input rate for this model. Budget all input at the standard rate and check usage before counting on reuse. | [Source](https://api.deepinfra.com/models/salesforce-sovereign-intelligence/SOV-Omni-1-Mini) |
| evren | Archived | 2 routes | EVREN no longer lists this ID in its public chat inventory. Historical usage records do not establish current availability. Check the account model list before reuse. | [Source](https://api.ssyz.org.tr/api/v1/public/llm-stats) |
| fireworks-ai | Access | `accounts/fireworks/models/muse-spark-open` | Standard Muse Spark Open uses US-only capacity. The regional premium is waived. Ultra-fast preview uses a separate router and does not have this location guarantee. | [Source](https://docs.fireworks.ai/serverless/pricing.md) |
| fireworks-ai | Archived | `accounts/fireworks/models/gpt-oss-120b` | The Fireworks card excludes serverless inference for this ID. A dedicated deployment would require its own connection. | [Source](https://fireworks.ai/models/fireworks/gpt-oss-120b) |
| fireworks-ai | Reasoning | `accounts/fireworks/models/glm-5p3` | Fireworks describes effort settings for GLM 5.2. The table gives no equivalent mapping for GLM 5.3. Leave reasoning_effort unset. | [Source](https://docs.fireworks.ai/api-reference/post-chatcompletions.md) |
| fireworks-ai | Reasoning | `accounts/fireworks/models/minimax-m4` | Leave reasoning_effort unset. The Fireworks Chat Completions guide lists no M4 effort mapping. JSON schema mode suppresses reasoning output. | [Source](https://docs.fireworks.ai/api-reference/post-chatcompletions.md) |
| fireworks-ai | Reasoning | `accounts/fireworks/models/kimi-k3p1-pro` | The published effort mapping covers Kimi K3. Leave reasoning_effort unset on K3.1 Pro unless the deployment confirms its own mapping. | [Source](https://docs.fireworks.ai/api-reference/post-chatcompletions.md) |
| fireworks-ai | Reasoning | `accounts/fireworks/models/hy4p1-flash` | Use the Fireworks serverless example without an effort override. The HY4.1 Flash card does not list selectable effort values. | [Source](https://app.fireworks.ai/models/fireworks/hy4p1-flash) |
| fireworks-ai | Reasoning | `accounts/fireworks/models/muse-spark-open` | Use the Fireworks serverless example without an effort override. The Muse Spark Open card does not list selectable effort values. | [Source](https://app.fireworks.ai/models/fireworks/muse-spark-open) |
| fireworks-ai | Reasoning | `accounts/fireworks/models/nemotron-3p5-super-vl` | Use the Fireworks serverless example without an effort override. The Nemotron 3.5 Super VL card does not list selectable effort values. | [Source](https://app.fireworks.ai/models/fireworks/nemotron-3p5-super-vl) |
| fireworks-ai | Reasoning | `accounts/fireworks/models/glm-5p4` | Use the serverless chat example without a reasoning override. Fireworks gives no effort mapping for GLM-5.4. | [Source](https://app.fireworks.ai/models/fireworks/glm-5p4) |
| fireworks-ai | Reasoning | `accounts/fireworks/models/inkling-2-small` | Use the serverless chat example without a reasoning override. Fireworks gives no effort mapping for Inkling 2 Small. | [Source](https://app.fireworks.ai/models/fireworks/inkling-2-small) |
| nvidia | Archived | `nvidia/nemotron-3-super-120b-a12b` | NVIDIA has deprecated this hosted endpoint. A partner endpoint or downloadable model has different access requirements. | [Source](https://build.nvidia.com/nvidia/nemotron-3-super-120b-a12b) |
| nvidia | Cache | `nvidia/nemotron-3.5-super-vl-120b-a12b` | The hosted request schema rejects extra fields and exposes no cache setting. Check usage.prompt_tokens_details.cached_tokens when returned. | [Source](https://build.nvidia.com/nvidia/nemotron-3.5-super-vl-120b-a12b/apireference.md) |
| nvidia | Cache | `nvidia/nemotron-3-ultra-550b-a55b` | The hosted request schema rejects extra fields and exposes no cache setting. Do not assume server-side reuse. | [Source](https://build.nvidia.com/nvidia/nemotron-3-ultra-550b-a55b/apireference.md) |
| nvidia | Cache | `nvidia/nemotron-3.5-lightning-30b-a3b` | The hosted request schema rejects extra fields and exposes no cache setting. Do not assume server-side reuse. | [Source](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/apireference.md) |
| openrouter | Access | `particle-ai/particle-1:free` | Free requests share account limits. Check the daily allowance and remaining requests before starting a session. A negative balance can block free requests. | [Source](https://openrouter.ai/docs/api/reference/limits) |
| openrouter | Archived | `meta/muse-ember-1.1:free` | OpenRouter returned no endpoints for this exact ID. Do not route to it or silently substitute another variant. | [Source](../../curation/evidence/openrouter-meta-muse-ember-1.1-free-empty-2026-12-20.json) |
| openrouter | Archived | `qwen/qwen3.8-flash-next` | OpenRouter returned no endpoints for this exact ID. Do not route to it or silently substitute another variant. | [Source](../../curation/evidence/openrouter-qwen-qwen3.8-flash-next-empty-2026-12-20.json) |
| openrouter | Archived | `moonshotai/kimi-k3:tee` | The exact Kimi K3 TEE ID is absent from the public model list. Both its offer and endpoint lookup returned HTTP 404. Do not substitute a different routing or privacy mode. | [Source](https://openrouter.ai/api/v1/models) |
| openrouter | Cache | `amazon/nova-2-lite-v1` | No active endpoint reported automatic caching. Check actual usage before budgeting for reuse. The endpoint flag covers implicit caching only. | [Source](https://openrouter.ai/api/v1/models/amazon/nova-2-lite-v1/endpoints) |
| openrouter | Cache | `juice/juice-1` | No active endpoint reported automatic caching. Check actual usage before budgeting for reuse. The endpoint flag covers implicit caching only. | [Source](https://openrouter.ai/api/v1/models/juice/juice-1/endpoints) |
| openrouter | Cache | `nvidia/nemotron-3-super-120b-a12b` | No active endpoint reported automatic caching. Check actual usage before budgeting for reuse. The endpoint flag covers implicit caching only. | [Source](https://openrouter.ai/api/v1/models/nvidia/nemotron-3-super-120b-a12b/endpoints) |
| openrouter | Cache | `prime-intellect/intellect-4:free` | No active endpoint reported automatic caching. Check actual usage before budgeting for reuse. The endpoint flag covers implicit caching only. | [Source](https://openrouter.ai/api/v1/models/prime-intellect/intellect-4:free/endpoints) |
| openrouter | Cache | `qwen/qwen3.8-flash` | No active endpoint reported automatic caching. Check actual usage before budgeting for reuse. The endpoint flag covers implicit caching only. | [Source](https://openrouter.ai/api/v1/models/qwen/qwen3.8-flash/endpoints) |
| openrouter | Cache | `qwen/qwen4-max` | No active endpoint reported automatic caching. Check actual usage before budgeting for reuse. The endpoint flag covers implicit caching only. | [Source](https://openrouter.ai/api/v1/models/qwen/qwen4-max/endpoints) |
| openrouter | Cache | `particle-ai/particle-1:free` | The active endpoint reports no implicit caching. Budget for the full input and check actual usage for cache hits. | [Source](https://openrouter.ai/api/v1/models/particle-ai/particle-1:free/endpoints) |
| openrouter | Tools | `juice/juice-1` | No active endpoint lists the tools parameter. Choose a route with a recorded tool round trip for function calls. | [Source](https://openrouter.ai/api/v1/models/juice/juice-1/endpoints) |
| subq | Access | `subq-savant-1.5` | Early access. Confirm that the Models API lists subq-savant-1.5 for your key. The latest alias may still point to 1.4. | [Source](https://docs.subq.ai/markdown/using-the-api/models.md) |
| subq | Output budget | 2 routes | Reasoning can exhaust a small budget before any answer appears. SubQ bills these tokens even if the response is empty. For Savant, SubQ recommends max_tokens above 16,000 or omitting it. Keep input and budget within the shared window. Temperature is fixed at 1. | [Source](https://docs.subq.ai/endpoints/chat-completions-api/) |
| tencent-tokenhub | Cache | 3 routes | Keep the shared prefix stable. TokenHub recommends reusing the same prompt_cache_key within a conversation. The key helps route requests and cannot guarantee a hit. | [Source](https://cloud.tencent.com/document/product/1823/131410) |
| togetherai | Archived | `Qwen/Qwen3.8-Flash` | The current model card says this ID is unavailable on Together Serverless. The revised retirement date does not confirm access. Prices and capabilities are historical. | [Source](https://www.together.ai/models/qwen3-8-flash) |
| togetherai | Archived | `Qwen/Qwen4-Max` | The current model card says this ID is unavailable on Together Serverless. The revised retirement date does not confirm access. Prices and capabilities are historical. | [Source](https://www.together.ai/models/qwen4-max) |
| togetherai | Reasoning | `meta-models/Muse-Spark-Open-816B-A42B` | Leave the reasoning toggle and effort unset. Together lists no model-specific controls for this hosted Muse Spark Open deployment. | [Source](https://docs.together.ai/docs/inference/chat/reasoning.md) |
| togetherai | Reasoning | `nvidia/NVIDIA-Nemotron-3.5-Super-VL` | Send the Together chat request without reasoning overrides. The reasoning guide gives no Super VL settings for this service. | [Source](https://docs.together.ai/docs/inference/chat/reasoning.md) |
| togetherai | Reasoning | `meta-models/Muse-Glimmer-30B` | The Together deployment example returns reasoning separately. Leave effort unset and avoid stopping on the end-of-message token, which cuts off tool calls. | [Source](https://dev.meta.ai/docs/muse-glimmer/deploy) |
| togetherai | Reasoning | `moonshotai/Kimi-K3.1-Pro` | Together returns reasoning_content separately and charges reasoning tokens at the output rate. Budget for both reasoning and the answer. | [Source](https://www.together.ai/blog/kimi-k3-1-pro-api) |
| togetherai | Reasoning | `deepseek-ai/DeepSeek-V4.1-Flash-1214-fast` | Use the Fast model ID without a reasoning override. The reasoning guide gives no effort mapping for this tier. | [Source](https://docs.together.ai/docs/inference/chat/reasoning.md) |
| togetherai | Reasoning | 2 routes | Use the Spot model ID without a reasoning override. The reasoning guide gives no effort mapping for this tier. | [Source](https://docs.together.ai/docs/inference/chat/reasoning.md) |
| togetherai | Tools | `deepseek-ai/DeepSeek-V4.1-Flash-1214-spot` | Together lists function calling for Standard and Fast. The 1214 Spot row has a dash in that column. Omit tools on this tier. | [Source](https://docs.together.ai/docs/serverless/models.md) |
| xai | Access | `grok-5-beta` | The Grok 5 beta requires an invitation for the enterprise team. Check access to grok-5-beta on the documented global Grok endpoint before use. | [Source](https://docs.grok.com/developers/grok-5-beta.md) |
| xai | Output budget | `grok-5-beta` | The default 128,000 output tokens include reasoning and function calls. Reserve room for the visible answer within the shared 576,000-token window. | [Source](https://docs.grok.com/developers/grok-5-beta.md) |
| xiaomi | Cache | 3 routes | Check usage.prompt_tokens_details.cached_tokens for actual reuse. The Chat Completions request reference has no cache switch. | [Source](https://mimo.mi.com/docs/en-US/api/chat/openai-api-post.md) |
