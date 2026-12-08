# Initial catalog shortlist

> Selection reviewed on 2026-12-06.

Start with the four existing Relavium provider IDs and EVREN. The four
built-ins cover widely used developer model families and provide continuity
for existing Relavium users. The Stack Overflow survey supports the adoption
case for these families. It reports respondents' model use and includes
multiple selections. EVREN is the requested addition and the first native
credit qualification case. [2026 Developer Survey model use](https://survey.stackoverflow.co/2026/technology/data/llm) ·
[EVREN qualification](evren-qualification.md)

## Provider and model scope

| Provider | Initial model drafts | First-party evidence |
| --- | --- | --- |
| [OpenAI](providers/openai.toml) | [GPT-6.2 Astra](models/openai/gpt-6.2-astra.toml), [GPT-6.2 Sol](models/openai/gpt-6.2-sol.toml), [GPT-6 Luna](models/openai/gpt-6-luna.toml) | [Astra](evidence/openai-gpt-6.2-astra-model.json), [Sol](evidence/openai-gpt-6.2-sol-model.json), [Luna](evidence/openai-gpt-6-luna-model.json) |
| [Anthropic](providers/anthropic.toml) | [Claude Opus 5.5](models/anthropic/claude-opus-5-5.toml), [Claude Sonnet 5.5](models/anthropic/claude-sonnet-5-5.toml), [Claude Haiku 5.5](models/anthropic/claude-haiku-5-5.toml) | [Opus](evidence/anthropic-claude-opus-5-5-model.json), [Sonnet](evidence/anthropic-claude-sonnet-5-5-model.json), [Haiku](evidence/anthropic-claude-haiku-5-5-model.json) |
| [Google Gemini API](providers/gemini.toml) | [Gemini 4 Carbon](models/gemini/gemini-4-carbon.toml), [Gemini 4 Neon](models/gemini/gemini-4-neon.toml), [Gemini 4 Hydrogen](models/gemini/gemini-4-hydrogen.toml) | [Carbon](evidence/gemini-gemini-4-carbon-model.json), [Neon](evidence/gemini-gemini-4-neon-model.json), [Hydrogen](evidence/gemini-gemini-4-hydrogen-model.json) |
| [DeepSeek](providers/deepseek.toml) | [DeepSeek V4.1 Flash](models/deepseek/deepseek-flash.toml), [DeepSeek V4 Pro](models/deepseek/deepseek-v4-pro.toml) | [Flash](evidence/deepseek-flash-model.json), [V4 Pro](evidence/deepseek-v4-pro-model.json) |
| [EVREN](providers/evren.toml) | Five direct chat or vision-chat models | [Model inventory and account verification](evren-qualification.md) |

These 16 first-batch entries use the provider's exact public API identifiers.
See [direct and hosted model coverage](model-coverage.md) for the expanded
set and the [provider intake queue](../docs/runbooks/provider-intake-queue.md)
for the qualification backlog.

The direct DeepSeek API uses the stable callable alias `deepseek-flash`.
The 2026-12-08 [provider documentation](https://api-docs.deepseek.com/) identifies
its current serving version as DeepSeek-V4.1-Flash-1017, following the
[2026-10-17 update](https://api-docs.deepseek.com/updates/).
The catalog display name identifies the V4.1 Flash family; the API ID
and deployment qualification remain unchanged. The alias may be updated
by the provider without a new callable ID.

## First source review

The 2026-12-06 review matched all 16 shortlist entries to their model IDs,
route templates and linked tariff evidence. The 11 models across the four
built-in providers have public USD tariff observations. All five EVREN models
have native CR observations marked for inspection while account settlement
remains open.

| Provider | Tariff evidence | Qualification still needed |
| --- | --- | --- |
| OpenAI | [Official pricing schedule](evidence/openai-pricing-developers-openai-com-00eaf917ab-2026-12-06.json) | Verify the named Responses route and its context and cache-write counters. |
| Anthropic | [Official pricing schedule](evidence/anthropic-pricing-platform-claude-com-db9898c694-2026-12-06.json) | Verify cache retention meters and the Haiku long-context threshold on the approved route. |
| Gemini | [Carbon](evidence/gemini-pricing-aistudio-google-com-865c344c4c-2026-12-06.json), [Neon](evidence/gemini-pricing-aistudio-google-com-93965bc4d3-2026-12-06.json), [Hydrogen](evidence/gemini-pricing-aistudio-google-com-5f77295502-2026-12-06.json) | Verify usage and implicit cache counters for the paid Developer API. |
| DeepSeek | [Official pricing schedule](evidence/deepseek-pricing-api-docs-deepseek-com-280758cc57-2026-12-06.json) | Verify cache-meter settlement and weekday peak rates with holiday coverage. |
| EVREN | [Public credit tariff](evidence/evren-pricing-api-ssyz-org-tr-4d73067b5f-2026-12-06.json) | Verify account terms, billable quantities, credit deductions and unknown outcomes. |

The public sources and attribution links are inventoried. Before release, the
catalog maintainer records the redistribution decision, attribution wording
and responsible reviewer for each source. The [broader price review](pricing-observations.md#unresolved-tariff-evidence)
tracks eight open tariffs for models outside this initial shortlist.

## Qualification details

- **Built-in identity.** Preserve the existing adapter and credential custody
  under each built-in ID. These are catalog metadata drafts for those IDs.
  Admit catalog data only through the Relavium-owned versioned schema.
- **OpenAI routes.** The preserved default is Chat Completions. The three first-batch
  model drafts name the Responses route to qualify workflow tool behavior
  on that route. Luna limits Chat Completions function calling to reasoning
  disabled. Astra and Sol have a distinct documented input cap of 922,000
  tokens in their model specifications. Runtime output and input guards need
  to preserve each documented bound.
- **Token limits.** OpenAI and Gemini drafts carry precise published context
  and output counts. Gemini drafts use the default synchronous output cap.
  The Anthropic and DeepSeek records carry observed IDs. Obtain exact
  integer limits for the admitted route before using their rounded public
  specifications as dispatch bounds.
- **Billing.** Dated price schedules follow their own evidence and admission
  review. OpenAI has long-context rate tiers, DeepSeek has time-dependent
  rates and EVREN reports native credits. Keep these facts tied to the
  approved route and meter.
- **Account discovery.** EVREN has a successful read-only account observation.
  The other four have first-party documentation for this shortlist.
  Before stable listing, verify route-specific streams, usage counters and
  capabilities through the main Relavium qualification plan.

[Relavium model and route contract](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/provider-and-model-resolution.md) ·
[Release gates](https://github.com/HodeTech/Relavium/blob/development/docs/roadmap/phases/mvp-9.md#decisions-and-release-gates)
