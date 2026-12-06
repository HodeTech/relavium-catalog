# EVREN qualification

> Public evidence reviewed on 2026-12-06.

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
