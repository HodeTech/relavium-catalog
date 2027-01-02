# EVREN qualification

## Public inventory on 2027-01-01

The [public feed](https://api.ssyz.org.tr/api/v1/public/llm-stats) still lists
14 IDs. The same four named chat deployments report online. Both archived
IDs remain absent. All 121 checked fields matched the expected values.
The feed gives no additional stream or tool receipts.

## Public inventory on 2026-12-29

The [public feed](https://api.ssyz.org.tr/api/v1/public/llm-stats) lists 14 IDs.
Four named chat deployments are online. The `auto` alias selects a model
at request time. [Gemma 4 26B MoE](models/evren/gemma-4-26b-moe.toml)
has a 262,144-token context and a 16,384-token completion limit. Its card
lists image input, a thinking switch, tools and structured output. The
public response omits the video flag. The [portal](https://evren.ssyz.org.tr/llm/models)
describes SSE streaming and automatic prefix reuse.

Gemma 4 31B and GLM-5.3 disappeared from the feed. Both are archived.
The text and tool receipts below apply only to their original IDs.
The three remaining previously tested routes retain their exact receipts.
Gemma 4 26B MoE still needs account discovery, a stream and a tool round trip.

## Model controls on 2026-12-15

The [authenticated model list](evidence/evren-model-controls-2026-12-15.json)
and [API schema](https://evren-llmapi.ssyz.org.tr/openapi.json) distinguish
a thinking switch from forwarded effort. DeepSeek Flash, GLM and Qwen
Flash Next accept effort forwarding. Preserve reported aliases and leave
the accepted set open when the gateway lists no finite set. Gemma has a
switch. Qwen VL has no reasoning control. All five expose tool support
and automatic caching. Four have earlier tool round-trip evidence.
GLM remains advertised. No paid inference was made for this review.
Account restrictions take precedence on the affected connection.

The [provider proposal](providers/evren.toml) describes the public
Chat Completions endpoint and the Bearer API-key format shown in the official
portal. The OpenAPI document declares account model listing and a quota
endpoint. A credential-free request to the account model endpoint returned
HTTP 401. The public model inventory and the account's accessible models are
different sources of evidence. The proposal includes the account discovery
recipe after the successful check below. Runtime use follows route approval.
[Official model and API documentation](https://evren.ssyz.org.tr/llm/models) ·
[OpenAPI document](https://evren-llmapi.ssyz.org.tr/openapi.json)

## Authorized account observation

On 2026-12-06, an authorized account returned HTTP 200 on three read-only
checks. The discovery response used the expected `data[]` model shape.

| Check | Result |
| --- | --- |
| `GET /v1/models` | The account could see 15 model IDs and all five public chat drafts below. It could also see the `auto` routing alias. |
| `GET /v1/terms/status` | The account reported accepted terms at the time of the check. |
| `GET /v1/quota` | The account could read its quota status. |

This observation covers authentication, discovery, terms status and access
to quota information. Text inference, streaming, charge settlement,
reset behavior and outcome-unknown cases still need qualification.

### Tariff and funding recheck on 2026-12-07

The approved route returned HTTP 200 from `GET /v1/models`,
`GET /v1/quota`, and `GET /v1/terms/status`. The account could see 15
models and reported accepted terms. The five explicit chat models each
reported CR rates per token for input, cached input, visible output and
reasoning. After converting to CR per million tokens, all 20 account rates
matched the public inventory. All 40 base and peak rate values in the model
TOMLs matched that inventory. The account and public responses both left
`auto` unpriced.

The quota response supplied the available and reserved credit amounts and
the token ceilings. The available credit balance was exhausted at the
check. The exact Relavium binding also needs an operator-approved CR
spending cap. The token ceiling governs token usage and the available
balance describes funding. The operator cap governs Relavium's reservations
in CR. Account identifiers and balances stay outside the catalog.

For charge qualification, use a funded test account and an exact model
with an approved spending cap. Capture one bounded, synthetic text
request with no tools. Check which token counters the final stream supplies
and compare the applicable rate with the authenticated
`GET /v1/requests/{request_id}` terminal charge. Record how cache and
reasoning quantities affect the charge. Retain an uncertain result when
the provider reports pending settlement or the charge cannot be reconciled.
Publish executable price records after the required conformance and signed
release checks. [OpenAPI document](https://evren-llmapi.ssyz.org.tr/openapi.json) ·
[Public tariff inventory](https://api.ssyz.org.tr/api/v1/public/llm-stats)

### Live text and settlement observation on 2026-12-07

A separately authorized credential reported zero available CR and a positive
daily token allowance. One synthetic `gemma-4-31b` Chat Completions request
used streaming, usage reporting and a 16-token output cap. EVREN admitted the
request and completed its SSE stream. It reported 20 input tokens, 16 output
tokens including 15 reasoning tokens, and zero cached tokens. The output
ended at the requested limit.

The authenticated request-status endpoint reported a terminal 0.0001 CR
rated charge, 0 CR collected and 0 CR outstanding. These are separate
provider fields. This observation establishes text-stream termination and
usage counters for the exact deployment and charge behavior for that attempt.
The [streaming evidence](evidence/evren-gemma-4-31b-sse-contract.json) records
this observation for `gemma-4-31b` on the approved route. The
[MVP-9 qualification checkpoint](qualification-2026-12-07.md) kept runtime
streaming eligibility on hold because the visible-text result was unavailable.
The December 8 text observation below supplies that evidence.
The dated rates remain observations while rounding, metering reconciliation,
reuse of the allowance across accounts and later charges need qualification.
Credential, response text and request identity stay outside this record.
[Official API contract](https://evren-llmapi.ssyz.org.tr/openapi.json)

### DeepSeek V4.1 Flash text observation on 2026-12-07

The approved EVREN API key could list the exact `deepseek-v4.1-flash`
deployment. One synthetic Chat Completions request used an output cap of
128 tokens and requested usage in the stream. The service returned HTTP 200
and the exact model ID. The SSE response contained visible text and reasoning
deltas, ended with `stop`, and sent `[DONE]`. The terminal usage frame
reported 35 input tokens and 17 output tokens, with 14 reasoning tokens
included in output and zero cache reads.

The [DeepSeek streaming evidence](evidence/evren-deepseek-v4.1-flash-sse-contract.json)
qualifies this exact model for text streaming on the default route.
The observation leaves price admission, effort controls, tools, vision
and structured output to their own qualification.
[Official API contract](https://evren-llmapi.ssyz.org.tr/openapi.json)

### DeepSeek V4.1 Flash tool round trip on 2026-12-07

The exact EVREN account model advertised caller-supplied function tools.
Two bounded streaming requests through Relavium's Chat Completions codec
verified one synthetic function call, typed arguments, replay of the
matching call ID with a fixed result, and a final text response. The first
stream ended with a tool call and 64 output tokens. The continuation ended
with a normal stop and 10 output tokens. No local tool was executed.
The [tool evidence](evidence/evren-deepseek-v4.1-flash-tool-round-trip.json)
applies to this model on EVREN's default route. Parallel calls, effort
values, cache behavior and billing keep their own qualification.

### Remaining EVREN chat deployments on 2026-12-08

Authenticated model discovery listed all four deployment IDs below. Each
synthetic text request used the default EVREN Chat Completions route, requested
usage in the stream and capped output at 256 tokens. Relavium's codec observed
visible text, a normal terminal stop and the provider's input and output
counts on each request. Each receipt binds the observation to the reviewed
recipient, authentication and effective request settings. The probe applied
the three explicit EVREN compatibility settings to the existing approved
route. Replay of the profile resolution against that unchanged definition
matched the catalog recipient, full authentication declaration and resolved
protocol, preset and compatibility fields for each deployment.

| API model ID | Input tokens | Output tokens | Receipt |
| --- | ---: | ---: | --- |
| `gemma-4-31b` | 31 | 78 | [Text stream](evidence/evren-gemma-4-31b-text-stream-2026-12-08.json) |
| `glm-5.3` | 27 | 124 | [Text stream](evidence/evren-glm-5.3-text-stream-2026-12-08.json) |
| `qwen3.8-flash-next` | 67 | 43 | [Text stream](evidence/evren-qwen3.8-flash-next-text-stream-2026-12-08.json) |
| `qwen3-vl-30b` | 23 | 4 | [Text stream](evidence/evren-qwen3-vl-30b-text-stream-2026-12-08.json) |

This round qualifies text streaming. Function tools, image input, effort
settings and billing require their own evidence.
[Official API contract](https://evren-llmapi.ssyz.org.tr/openapi.json)

## Public model observations

The portal reported 15 entries. The five explicit chat or vision-chat IDs
below seed the draft. Treat the context and output limits as dated provider
observations. Capabilities such as tools, reasoning effort and structured
output need account and route conformance before admission.
[Official public inventory](https://api.ssyz.org.tr/api/v1/public/llm-stats)

| API model ID | Portal task | Context tokens | Max output tokens | Underlying ID reported by the portal |
| --- | --- | ---: | ---: | --- |
| `deepseek-v4.1-flash` | `chat` | 1,048,576 | 65,536 | `deepseek/deepseek-v4.1-flash` |
| `gemma-4-31b` | `chat` | 262,144 | 16,384 | `google/gemma-4-31b` |
| `glm-5.3` | `chat` | 524,288 | 16,384 | `zai/glm-5.3-fp8` |
| `qwen3.8-flash-next` | `chat` | 262,144 | 16,384 | `qwen/qwen3.8-flash-next` |
| `qwen3-vl-30b` | `vision_chat` | 262,144 | 16,384 | `qwen/qwen3-vl-30b-a3b` |

The supplied model name for requests is the API model ID. The reported
underlying ID is descriptive evidence for the deployed model.

The gateway's `auto` entry needs a bound on selected models, supported
features and charge before strict admission. OCR, embedding, reranking,
moderation, audio and decision endpoints have their own qualification scope.
The draft uses a base chat route. The public schema also declares other chat
interfaces, which need separate route evidence. [OpenAPI document](https://evren-llmapi.ssyz.org.tr/openapi.json)

## Credit and access qualification

The portal reports native `CR` with quantity denominators that vary by task.
Preserve the provider-scoped unit and qualify reset boundaries, credit caps,
effective dates, charging meters and ambiguous outcomes before representing
prices. Terms, retention and listing approval are still needed for activation.
An operator accepts terms through the provider's own interface.
[Public model inventory](https://api.ssyz.org.tr/api/v1/public/llm-stats) ·
[Relavium EVREN qualification contract](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/provider-protocol-profiles.md#evren-qualification)

The [API contract evidence](evidence/evren-api-contract.json) and
[model inventory evidence](evidence/evren-public-model-inventory.json) use the
observation time for their applicability in this draft. Any future priced
record needs separate evidence for the effective time and scope of its rates.
The [official mark](https://evren.ssyz.org.tr/evren-mark.png) is a reference
for brand review. Obtain the applicable asset permissions before bundling it.

The tool round-trip receipt binds the API recipient, authentication mode and model
request overrides. A profile change requires fresh qualification.

### Catalog-wide tool round-trip audit on 2026-12-08

Gemma 4 31B, Qwen 3.8 Flash Next and Qwen3 VL 30B each completed a bounded
tool call and result replay on the same effective profile used for their
reviewed text streams. Each final response confirmed the supplied synthetic
result. The [Gemma receipt](evidence/evren-gemma-4-31b-tool-round-trip-2026-12-08.json),
[Qwen Flash Next receipt](evidence/evren-qwen3.8-flash-next-tool-round-trip-2026-12-08.json)
and [Qwen VL receipt](evidence/evren-qwen3-vl-30b-tool-round-trip-2026-12-08.json)
record the exact route and output counters. Two GLM-5.3 first-round requests
returned HTTP 503. Its tool claim stays provider-reported pending a complete
round trip. See the [tool calling audit](tool-calling-audit-2026-12-08.md).
