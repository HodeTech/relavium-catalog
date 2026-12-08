# Tool calling audit

Reviewed on 2026-12-08. The catalog contains 20 providers and 145 exact
provider, route and model deployments. Each source TOML carries a tool
status. Build the complete per-deployment report with
`python3 -B scripts/normalize_catalog.py curation staging 1 1 --report`.
The report includes explicit model IDs, protocol, route, source and reviewed
round-trip references. The signed runtime proof still needs the exact current
profile, an approved connection and signed catalog or bundled trust.

## Coverage

| Provider | Deployments | Verified exact catalog round trip | Documented | Advertised | Unverified |
| --- | ---: | ---: | ---: | ---: | ---: |
| Alibaba Cloud | 3 | 0 | 3 | 0 | 0 |
| Amazon Bedrock | 26 | 0 | 15 | 0 | 11 |
| Anthropic | 8 | 0 | 8 | 0 | 0 |
| DeepInfra | 10 | 0 | 1 | 9 | 0 |
| DeepSeek | 2 | 0 | 2 | 0 | 0 |
| EVREN | 5 | 4 | 0 | 1 | 0 |
| Fireworks AI | 4 | 0 | 4 | 0 | 0 |
| Gemini | 7 | 0 | 7 | 0 | 0 |
| Meta | 3 | 0 | 3 | 0 | 0 |
| MiniMax | 3 | 0 | 3 | 0 | 0 |
| Moonshot AI | 2 | 0 | 2 | 0 | 0 |
| NVIDIA | 4 | 0 | 1 | 0 | 3 |
| OpenAI | 12 | 0 | 12 | 0 | 0 |
| OpenRouter | 36 | 0 | 0 | 36 | 0 |
| SubQ | 1 | 0 | 1 | 0 | 0 |
| Tencent TokenHub | 2 | 0 | 2 | 0 | 0 |
| Together AI | 9 | 0 | 9 | 0 | 0 |
| xAI | 1 | 0 | 1 | 0 | 0 |
| Xiaomi | 3 | 0 | 3 | 0 | 0 |
| Z.AI | 4 | 0 | 4 | 0 | 0 |
| **Total** | **145** | **4** | **81** | **46** | **14** |

The audit adds tool-specific official documentation to 51 deployments.
Bedrock model cards describe different support on runtime and mantle. The
checked-in source associates the tool claim with the configured host and
model. The remaining 11 Bedrock and three NVIDIA entries lack an explicit
tool statement for their exact hosted route. Capability claims for a
different endpoint, interface, or self-hosted checkpoint do not fill a
hosted route's evidence gap. OpenRouter's inventory describes the model
offers. Upstream selection and provider-specific availability need separate
qualification. A credential-free recheck listed all 36 OpenRouter IDs
with tools among their supported parameters. DeepInfra's public endpoint
listed all ten tracked IDs and exposed no tool capability field in that
response. The model's existing exact official documentation or previously
reviewed source claim remains the relevant evidence.

## Live observations

Two authorized connections were available: the approved EVREN default
route and the official DeepSeek adapter. The isolated probe sent a synthetic
description and one function schema with a 256-token output cap. It checked
the returned function name and arguments, replayed the matching call ID
with a fixed result, and checked the final text and terminal usage. The
probe used the Relavium adapters. No tool process, file action, workspace
data or account identity was used as test content.

| Connection and exact model | Call output tokens | Replay output tokens | Observation |
| --- | ---: | ---: | --- |
| EVREN `deepseek-v4.1-flash` | 64 | 10 | Prior exact route proof retained |
| EVREN `gemma-4-31b` | 102 | 85 | Exact route passed |
| EVREN `qwen3.8-flash-next` | 74 | 29 | Exact route passed |
| EVREN `qwen3-vl-30b` | 22 | 2 | Exact route passed when the requested final response directly matched the supplied color |
| EVREN `glm-5.3` | — | — | HTTP 503 on both observations, at 12:42 and 12:50 UTC. The request outcomes are unconfirmed. |
| DeepSeek `deepseek-flash` | 47 | 1 | Official native adapter passed with effort off |
| DeepSeek `deepseek-v4-pro` | 46 | 1 | Official native adapter passed with effort off |

The [EVREN records](evren-qualification.md) carry the profile digests and
the separate text-stream evidence. The initial Qwen VL run produced a
valid tool call and final text without confirming that the text reflected
the tool result. A subsequent bounded probe with a directly checkable
answer confirmed replay. The GLM account endpoint advertised tool support
and its reviewed text stream remains available. The 503 responses establish
an unavailable or unconfirmed attempt. They do not establish the cause
inside the provider or an unsupported tool feature.

The official DeepSeek observations qualify the native adapter configuration
used by Relavium. They do not supply a round-trip proof for the catalog's
portable wire profile. [DeepSeek chat API](https://api-docs.deepseek.com/api/create-chat-completion/)

## Continue the live matrix

Use an approved test account for each provider. Resolve the declared region,
serving endpoint, model ID and API protocol before testing. For a routed
offer, record the upstream serving binding when it can be identified and
keep unknown routing facts explicit. Establish account availability
separately, including any required billing allowance. Test one fixed synthetic
tool, verify the call and arguments, return a matching call ID and validate
the terminal response. Check streaming and tool results independently.
An account denial, quota refusal, provider overload, deadline, or unknown
outcome leaves qualification open. Check the request's status, when the
provider returns a usable identifier, before repeating an uncertain attempt.
Only reviewed exact-profile receipts can enable catalog-backed tools.
