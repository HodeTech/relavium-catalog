# Provider intake queue

> Initial queue recorded on 2026-12-06.

This queue records 52 candidates for source, route, account and billing review.
The [initial catalog shortlist](../../curation/initial-catalog.md) covers
EVREN and the four existing Relavium provider IDs. Subsequent review batches
broaden model operators, hosts and account-specific deployments. The group
order expresses qualification priority.
Comparable public provider-wide usage totals are unavailable for a global
most-used ranking.

An official link supports intake and guides the route review. Before
publication, verify the actual service and region, access terms, documented
credential mode, account discovery, limits, prices, provenance and the shared
schema. Follow the [contribution runbook](contribute-catalog-data.md) and the
[Relavium release gates](https://github.com/HodeTech/Relavium/blob/development/docs/roadmap/phases/mvp-9.md#decisions-and-release-gates).

The queue includes providers awaiting their first model record. The
[curation tree](../../curation/README.md) contains the EVREN proposal and
other provider drafts with model records. See
[direct and hosted model coverage](../../curation/model-coverage.md) for the
expanded source set and its qualification tasks. The built-in rows retain
their existing identities and await parity checks against the exported schema.

## Initial catalog shortlist

Maintain the existing IDs for the four built-ins. For generic connections,
qualify one exact default route before broadening protocol support.
[EVREN review and source draft](../../curation/evren-qualification.md)

| Candidate ID | Provider | Intake focus | Official source |
| --- | --- | --- | --- |
| `evren` | EVREN | Requested addition | [Official documentation](https://evren.ssyz.org.tr/llm/models) |
| `openai` | OpenAI | Built-in parity | [Official documentation](https://developers.openai.com/api/docs/models) |
| `anthropic` | Anthropic | Built-in parity | [Official documentation](https://platform.claude.com/docs/en/models/overview) |
| `gemini` | Google Gemini API | Built-in parity | [Official documentation](https://aistudio.google.com/docs/models) |
| `deepseek` | DeepSeek | Built-in parity | [Official documentation](https://api-docs.deepseek.com/) |

## Further model API and hosted inference qualification

| Candidate ID | Provider | Intake focus | Official source |
| --- | --- | --- | --- |
| `mistral` | Mistral AI | Native and preview interoperability routes need separate review | [Official documentation](https://docs.mistral.ai/inference/conversations/chat-completion) |
| `xai` | xAI | Qualify the current Responses route | [Official documentation](https://docs.grok.com/developers/rest-api-reference/inference) |
| `groq` | Groq | Hosted inference | [Official documentation](https://console.groq.com/docs/openai) |
| `cerebras` | Cerebras | Hosted inference | [Official documentation](https://inference-docs.cerebras.ai/introduction) |
| `togetherai` | Together AI | Hosted inference | [Official documentation](https://docs.together.ai/docs/inference/openai-compatibility) |
| `fireworks-ai` | Fireworks AI | Hosted inference | [Official documentation](https://docs.fireworks.ai/getting-started/quickstart) |
| `deepinfra` | DeepInfra | Hosted inference | [Official documentation](https://deepinfra.com/blog/glm-5-3-flash-documentation-integration-guide) |
| `nvidia` | NVIDIA NIM | Hosted inference | [Official documentation](https://docs.api.nvidia.com/nim/) |
| `openrouter` | OpenRouter | Hosted gateway | [Official documentation](https://openrouter.ai/docs/quickstart) |

## Additional direct and hosted API candidates

Qualify the provider's exact billing plan and location, the supported task,
and the API protocol separately. Keep alternative gateways and deployment
variants on distinct reviewed routes where an account or region changes the
product reached.

| Candidate ID | Provider | Intake focus | Official source |
| --- | --- | --- | --- |
| `alibaba` | Alibaba Cloud Model Studio | Model operator | [Official documentation](https://www.alibabacloud.com/help/en/model-studio/more-tools) |
| `moonshotai` | Moonshot AI | Model operator | [Official documentation](https://platform.kimi.ai/docs/api/chat) |
| `zai` | Z.AI | Model operator | [Official documentation](https://docs.z.ai/api-reference/llm/chat-completion) |
| `minimax` | MiniMax | Model operator | [Official documentation](https://platform.minimax.io/docs/guides/quickstart) |
| `meta` | Meta Model API | Model operator | [Official documentation](https://dev.meta.ai/docs/overview) |
| `subq` | SubQ | Savant preview route | [Official documentation](https://docs.subq.ai/using-the-api/models/) |
| `stepfun-ai` | StepFun Global | Model operator | [Official documentation](https://platform.stepfun.ai/docs/en/overview/concept) |
| `xiaomi` | Xiaomi MiMo | Model operator | [Official documentation](https://platform.xiaomimimo.com/#/docs) |
| `cohere` | Cohere | Model operator | [Official documentation](https://docs.cohere.com/docs/compatibility-api) |
| `perplexity` | Perplexity API | Model operator | [Official documentation](https://docs.perplexity.ai/docs/sonar/quickstart) |
| `upstage` | Upstage | Model operator | [Official documentation](https://console.upstage.ai/api/chat) |
| `inception` | Inception Labs | Model operator | [Official documentation](https://docs.inceptionlabs.ai/get-started/models) |
| `sarvam` | Sarvam AI | Model operator | [Official documentation](https://docs.sarvam.ai/api/token-factory/chat-completions) |
| `longcat` | LongCat | Model operator | [Official documentation](https://longcat.chat/platform/docs/) |
| `sambanova` | SambaNova | Hosted inference | [Official documentation](https://docs.sambanova.ai/docs/en/get-started/quickstart) |
| `baseten` | Baseten | Hosted inference | [Official documentation](https://docs.baseten.co/inference/model-apis/overview) |
| `nebius` | Nebius Token Factory | Hosted inference | [Official documentation](https://docs.tokenfactory.nebius.com/) |
| `novita-ai` | Novita AI | Hosted inference | [Official documentation](https://novita.ai/docs/guides/introduction) |
| `chutes` | Chutes | Hosted inference | [Official documentation](https://chutes.ai/docs) |
| `siliconflow` | SiliconFlow | Hosted inference | [Official documentation](https://docs.siliconflow.com/en/api-reference/chat-completions/chat-completions) |
| `coreweave-inference` | CoreWeave Inference | Hosted inference | [Official documentation](https://docs.coreweave.com/products/inference/serverless) |
| `digitalocean` | DigitalOcean Gradient | Hosted inference | [Official documentation](https://docs.digitalocean.com/products/inference/how-to/use-serverless-inference/) |
| `ovhcloud` | OVHcloud AI Endpoints | Hosted inference | [Official documentation](https://docs.ovhcloud.com/en/guides/public-cloud/ai-machine-learning/ai-endpoints-getting-started) |
| `scaleway` | Scaleway Generative APIs | Hosted inference | [Official documentation](https://www.scaleway.com/en/developers/api/generative-apis) |
| `vultr` | Vultr Inference | Hosted inference | [Official documentation](https://docs.vultr.com/public/doc-assets/pdfs/collection_item/products-serverless-inference.pdf) |
| `venice` | Venice AI | Hosted inference | [Official documentation](https://docs.venice.ai/overview/about-venice) |
| `friendli` | FriendliAI | Hosted inference | [Official documentation](https://friendli.ai/docs/openapi/model-apis/chat-completions) |

## Deployment-bound candidates

Establish the actual account, deployment and region before proposing a route.
Record the host approval and credential method for that specific deployment.

| Candidate ID | Provider | Intake focus | Official source |
| --- | --- | --- | --- |
| `amazon-bedrock` | Amazon Bedrock | Deployment-bound | [Official documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/models-supported.html) |
| `azure` | Azure OpenAI | Deployment-bound | [Official documentation](https://learn.microsoft.com/en-us/azure/foundry/openai/latest) |
| `google-vertex` | Google Cloud Vertex AI | Deployment-bound | [Official documentation](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/google-models) |
| `watsonx` | IBM watsonx.ai | Deployment-bound | [Official documentation](https://cloud.ibm.com/docs/apis/watsonx-ai) |
| `oci` | Oracle Cloud Generative AI | Deployment-bound | [Official documentation](https://docs.oracle.com/en-us/iaas/Content/generative-ai/pretrained-models.htm) |
| `cloudflare-workers-ai` | Cloudflare Workers AI | Deployment-bound | [Official documentation](https://developers.cloudflare.com/workers-ai/configuration/open-ai-compatibility/) |
| `databricks` | Databricks Mosaic AI | Deployment-bound | [Official documentation](https://docs.databricks.com/aws/en/machine-learning/foundation-model-apis) |
| `snowflake-cortex` | Snowflake Cortex | Deployment-bound | [Official documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-rest-api) |
| `byteplus` | BytePlus ModelArk | Deployment-bound | [Official documentation](https://docs.byteplus.com/en/docs/modelark/context-cache) |
| `huawei-maas` | Huawei Cloud ModelArts MaaS | Deployment-bound | [Official documentation](https://support.huaweicloud.com/model-call-maas/model-call-021.html) |
| `tencent-tokenhub` | Tencent Cloud TokenHub | Deployment-bound | [Official documentation](https://cloud.tencent.com/document/product/1823/130050) |
