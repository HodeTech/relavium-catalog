# MVP-9 provider and deployment qualification checkpoint

Observed on 2026-12-07 against publisher `b7a2733` and Relavium
`e692b5aa3`. The [deployment inventory](qualification-2026-12-07.json) is a
dated snapshot, not a runtime allowlist. It records 20 providers, 25 declared
routes (24 contain model records) and 145 distinct exact deployments.
Rebuild the current source inventory with
`python3 -B scripts/normalize_catalog.py curation staging 1 1 --report`.

## Source and account observations

- All 20 provider documentation entry points and 171 distinct evidence
  URLs returned HTTP 200 under bounded, credential-free reads. An exact
  case-sensitive ID was present in the returned bytes for 203 evidence
  references. HTTP success and string presence alone do not reconfirm the
  semantics of every capability or tariff; the dated tracked sources remain
  the basis for the documented facts. No lifecycle status is asserted by
  an absent lifecycle field.
- [OpenRouter](https://openrouter.ai/api/v1/models),
  [DeepInfra](https://api.deepinfra.com/models/list) and
  [EVREN](https://api.ssyz.org.tr/api/v1/public/llm-stats) publicly listed
  all 36, 10 and 5 respective catalog IDs. All 51 are **public listing**
  observations, not an account listing or callable model guarantee. The
  new public inventory evidence records hold the observation time and
  response hash; account information stays out of source curation.
- No current approved account connection was available for a new live probe.
  The CLI registry reported OpenAI and DeepSeek without a registered key;
  EVREN, NVIDIA and Together AI were removed. No supported provider-key
  environment variable was present. Removed bindings were not recovered or
  reused. No paid or otherwise authenticated request was sent. This is not
  evidence that the models are unavailable to any account.

| Provider | Declared routes | Deployments | New authenticated proof |
|---|---:|---:|---|
| Alibaba | 1 | 3 | Owed |
| Amazon Bedrock | 5 | 26 | Owed; exact inference profile, endpoint, IAM and geography |
| Anthropic | 1 | 8 | Owed |
| DeepInfra | 1 | 10 | Owed; public listing rechecked |
| DeepSeek | 1 | 2 | Owed |
| EVREN | 1 | 5 | Owed; DeepSeek qualified; Gemma historical evidence held |
| Fireworks AI | 1 | 4 | Owed |
| Gemini | 1 | 7 | Owed |
| Meta | 1 | 3 | Owed |
| MiniMax | 1 | 3 | Owed |
| Moonshot AI | 1 | 2 | Owed |
| NVIDIA | 1 | 4 | Owed |
| OpenAI | 2 | 12 | Owed; all 12 use `responses`, default has no curated deployment |
| OpenRouter | 1 | 36 | Owed; public listing rechecked; no upstream pinned |
| SubQ | 1 | 1 | Owed |
| Tencent TokenHub | 1 | 2 | Owed |
| Together AI | 1 | 9 | Owed |
| xAI | 1 | 1 | Owed |
| Xiaomi | 1 | 3 | Owed |
| Z.AI | 1 | 4 | Owed |

The two existing narrow conformance records are EVREN `default` /
`gemma-4-31b` and `default` / `deepseek-v4.1-flash`. Their earlier
[qualification notes](evren-qualification.md) retain the actual terminal
observations. DeepSeek explicitly retained the visible-text observation;
Gemma's earlier accepted stream/usage record does not independently retain
visible-text proof and is held for that additional check. The other 143
deployments lack an exact text stream conformance reference; only DeepSeek
now has the complete recorded text-stream evidence. No additional tools,
image input, structured output, effort level
or cache behavior was live-verified in this checkpoint. The data compiler
keeps their declared features as evidence-scoped metadata without granting a
positive runtime streaming flag. 91 deployments have documented capability
metadata, 53 advertised and one unverified; 101 lack at least one numeric
limit. Built-in native adapter continuity is governed separately by the
existing Relavium contract.

## Billing observations (not charge settlement)

- All 40 EVREN base/peak tariff values for the five deployed IDs match the
  public CR per million token rates, including cached input and reasoning.
  The source reports the same effective instant, weekday 09:00–18:00 Istanbul
  multiplier, excluded date and zero flat/minimum charge. The previous
  charge example is not sufficient to qualify the complete credit tariff.
- DeepInfra's ten public base input and output values match the tracked
  undiscounted cents-per-token rates after conversion to USD per million.
  Promotions, cache and service-tier terms require separate confirmation.
- OpenRouter's base input/output and available cache-read comparison matched
  for 33 deployments. Two changed public prices (`deepseek/deepseek-v4-pro`,
  `z-ai/glm-5.3-flash`) and one time-dependent snapshot
  (`minimax/minimax-m3.1-flash`) are appended to the respective TOMLs rather
  than overwriting history. The latter matches its previously noted
  15:00–01:00 UTC override. No account rate, effective date or upstream is
  inferred. All remain observation-only.
- Normalization yields 31 representable rate periods and holds 114 model
  deployments (44 observation-only, 33 multiple invoice scopes, 27
  unqualified conditions, 8 no rate observation, 2 calendar dates requiring
  qualification). A representable period is a candidate, not signed price
  authority. Account-specific tariffs, cache/reasoning metering and
  settlement are still owed; unavailable rates do not mean free inference.

The exact deployment inventory lists the protocol, base URL, authentication,
source path and evidence, declared limits and lifecycle, capability facts,
effort/cache metadata, public inventory recheck where applicable, and the
missing current account, conformance and billing evidence for each row. Use
that record to resume with an authorized test account rather than attempting
the all-provider probe against unconnected accounts.

## Publication boundary

The curated data and local normalized candidate are not stable publication.
Use the existing approved Pages roster for packaged setup, and retain the
separate stable signing and operational gates. No production trust roots,
publisher custody or stable installation were established by this audit.

## Later evidence on the same development branch

Commit `0a20b4b` records a separate EVREN DeepSeek V4.1 Flash tool
round trip. The [exact route evidence](evidence/evren-deepseek-v4.1-flash-tool-round-trip.json)
records a single synthetic function call, fixed result replay and a final
visible-text stop with bounded output. It is not evidence of actual local
command execution or parallel calls. The later evidence was not produced
by the credential-free public audit above; the inventory's DeepSeek row
records the additional reference and the originating commit. All other
feature and billing qualifications remain independent. No current account
binding was available to this audit on recheck, so this evidence does not
establish access for the current operator account.

## Direct tariff and lifecycle source recheck

A subsequent semantic check, separate from HTTP reachability, compared 37
additional exact deployments with their first-party sources. The deployment
inventory records the scope of each comparison (public tariffs, not account
settlement). OpenAI's twelve model cards confirmed the Responses operation,
base text-token and listed cache rates, context and output limits. Most cards
also specify a separate maximum input; it is recorded as a source observation,
not silently conflated with the total context window. GPT-5.5's session-scoped
long-context tariff remains held. The direct Claude, DeepSeek, Gemini,
MiniMax, Z.AI and xAI Standard/global tariff tables matched the corresponding
recorded values in the reviewed scopes. Gemini's January 2027 transitions,
DeepSeek's weekday/holiday conditions, cache storage and alternate processing
rates retain their separate qualification. These comparisons do not verify
account-specific discounts, actual usage or the complete price function.

Claude's direct [lifecycle table](https://platform.claude.com/docs/en/about-claude/model-deprecations)
confirmed all eight exact IDs active. Its earliest possible retirement dates
are not scheduled retirement instants. NVIDIA's [model card](https://build.nvidia.com/nvidia/nemotron-3-super-120b-a12b)
confirms that the hosted free Nemotron 3 Super endpoint is deprecated; the
partner and self-hosted deployments are different routes. Fireworks' [model
card](https://fireworks.ai/models/fireworks/gpt-oss-120b) still distinguishes
its on-demand Ready deployment from its unsupported serverless route. Keep
that excluded serverless entry unqualified, rather than calling the model
retired. All other unknown lifecycle facts remain unknown.

The two versioned Oregon AWS Price List snapshots (Bedrock and Bedrock
Foundation Models, as identified in the existing source review) also matched
all 58 explicitly referenced SKU meter cells across 20 Bedrock deployments.
The per-deployment recheck records the published AWS term effective date,
original 1K/1M-token unit, converted USD value, exact SKU and model/feature
attributes. This confirms those cells, not other region/inference-profile
prices or account settlement. Six Bedrock records have no SKU reference in
this source batch; their separately documented tariff observations are not
represented as an independent numeric SKU recheck.

Together AI's exact nine serverless rows, Meta's three Standard model
tariffs (including Ember's inclusive 200K boundary), and Tencent's two
Singapore CNY list tariffs also match in the reviewed scopes. Tencent's
Hy4 50% promotion continues through 2026-12-31 23:59:59 Beijing time;
Hy4 Flash's promotion ended 2026-11-30. The [SubQ model page](https://docs.subq.ai/using-the-api/models/)
now advertises free input (text and image), cached input and output.
The current page provides neither a qualifying effective date nor account
settlement evidence. The inventory records the changed advertisement and
response hash; the prior nonzero preview observations remain historical
and held, and no zero-price record is admitted. This brings the total
numeric/advertised tariff recheck to 123 exact deployments, including
changed observations. Unchecked tariff scopes and the other 22
deployments retain their explicit evidence gaps.

A final registry status recheck found EVREN enabled again but still without
a current registered key; NVIDIA and Together AI remained removed. This did
not change the account qualification boundary or enable a live probe.

The remaining fourteen deployments with price observations were also
compared: three Fireworks Standard shared serverless model-card rows,
the two Moonshot realtime input/output and cache TTL rows in the official
embedded pricing table, three Xiaomi pay-as-you-go cards (both USD and
CNY), and the six Bedrock model-card/price-table rows not covered by the
earlier SKU comparison. For Bedrock, the exact Global or US/Geo profile,
Standard rate and listed cache meter match; GLM 5.3/5.4 Priority and Flex
multipliers also match. These are distinct observations from the exact
SKU cells. All 137 priced deployments have at least one scoped current
tariff comparison, including drift; no complete account price function
or missing effective date is inferred.

The eight rows without numeric price observations retain explicit holds.
[Alibaba Token Plan](https://www.alibabacloud.com/help/en/model-studio/token-plan-personal-overview)
lists the three exact IDs and deducts subscription Credits, with a limited
night discount on Qwen3.8 Max/Flash; the exact per-model rate function is
not published there. Its [usage policy](https://www.alibabacloud.com/help/en/model-studio/token-plan-permissions-and-usage)
restricts use to interactive coding/agent tools, excluding unattended
automation and application backends. Require that policy to be enforced
and obtain an authorized interactive account before enabling any of these
deployments; do not send a scripted qualification probe using a Token Plan
key. [NVIDIA's hosted developer program](https://docs.api.nvidia.com/nim/docs/product)
offers prototype access subject to entitlement, not unrestricted production
use or a general zero-price contract. The four hosted rows stay held;
self-hosted and enterprise licenses are distinct. Fireworks gpt-oss-120b
is unsupported on the reviewed serverless route. Its on-demand price
does not belong to this deployment.

### Bedrock lifecycle follow-up

First-party model cards list 24 of the 26 cataloged Bedrock deployments
as Active. The [AWS Legacy lifecycle table](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle-legacy.html)
lists the exact Oregon runtime Devstral 2 and Qwen3 Coder 480B IDs as
Legacy, beginning 2026-09-30 with a published EOL date of 2027-03-30.
AWS defines Legacy as deprecated and restricts new customers and inactive
accounts. The TOMLs carry the observed deprecated status; the inventory
retains the source calendar date and the eligibility hold. Do not infer
a retirement instant from the date or first-party model status from the
Bedrock route. Active model-card observations also do not establish
regional account eligibility or a future retirement schedule. The new
records preserve exact model ID, route, source and observed state.

Independent Luna and Terra reviews of `7efe695` checked the exact
Bedrock lifecycle source and route mapping. A separate projection
comparison against `8612d3c` found the same 107 public models,
providers, capabilities and prices. Only 26 Bedrock `modelSources`
arrays and 26 new source records differ; the locally reviewed projection
digest is now `073d9c90276e1c3fc462f7aba7747d3899340653c4866eb3194d37e4cf0e488d`.
The existing live Pages publication remains unchanged.
