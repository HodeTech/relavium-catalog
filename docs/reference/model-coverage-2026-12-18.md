# Deployment audit · 2026-12-18 UTC

The [source review](../../curation/model-coverage.md#inventory-refresh-2026-12-18) covers 190 exact routes across 20 providers.
Follow an ID to inspect its sources, parameters and dated prices. For a fresh machine-readable
review, run `python3.11 -B scripts/compare_catalog.py curation` and inspect `coverage`.

- **Selection** compares the browser candidate with signed setup 1/4. Both contain 134 routes.
  Browser only adds 14, setup only retains four omitted from the candidate, and 38 are draft only.
- **Stream** requires an observed visible text stream on the exact profile. Five have this proof.
  **Tools** records a completed tool round trip on four. Reported means the provider lists support.
  Documented means the API guide describes it. Neither guarantees access with a particular key.
- **Context / output** uses tokens. K and M preserve approximate provider labels.
  Shared means input and output draw on one window. A default budget is not a cap.
- **Cache** shows the documented method or an endpoint observation. Fractions count active
  endpoints reporting implicit caching. Prefix hits alone leave activation open.
- **Reasoning** summarizes available controls. A model that always reasons may still lack
  published settings. Follow its ID for permitted combinations, aliases and token budgets.
- **Price** counts dated observations in the draft, including historical quotes.
  A hidden price has observations in the draft but none in the browser candidate.
  No prices in this table activate runtime billing.
- **Open fields** lists outstanding data. A dash in another column means no qualifying record.
  A missing declaration does not establish that a feature is unsupported.
  A dash under open fields means the tracked metadata is complete, independent of live tests.

## Coverage

| Outstanding field | Browser (148) | All (190) |
|---|---:|---:|
| Cache activation | 18 | 25 |
| Reasoning controls | 17 | 20 |
| Tool support | 11 | 13 |
| Exact context | 33 | 35 |
| Exact output cap | 68 | 72 |
| No output constraint on file | 23 | 25 |
| Streaming declaration | 0 | 4 |
| Structured output | 20 | 22 |
| Image input | 10 | 11 |
| Audio input | 51 | 56 |
| Video input | 37 | 41 |
| Parallel tools | 85 | 121 |
| Price observation | 6 | 8 |

Counts overlap. Of the 72 routes without a standalone or per-mode exact output cap,
27 supply a shorthand label, 20 share the context window, and 25 supply neither.
Of 35 missing an exact context size, 34 have a published approximation.
Across all 190 routes, 37 have no gaps in the fields above. For 153, at least one
field is open. The counts include archived routes.

## Route details

### Alibaba Cloud Model Studio (Singapore Token Plan) (3 of 3 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`qwen3.8-flash`](../../curation/models/alibaba/qwen3.8-flash.toml) | Both | — | Documented | 1000000 / 131072 | Auto + explicit ≥1024 | toggle | — | audio input, parallel tools, price observation |
| [`qwen3.8-max`](../../curation/models/alibaba/qwen3.8-max.toml) | Both | — | Documented | 1000000 / 131072 | Auto + explicit ≥1024 | toggle | — | audio input, parallel tools, price observation |
| [`qwen4-max`](../../curation/models/alibaba/qwen4-max.toml) | Both | — | Documented | 1000000 / 262144 thinking, 131072 off | Auto + explicit ≥1024 | Default high, 4 levels, toggle, budget | — | audio input, price observation |

### Amazon Bedrock (US West Oregon) (28 of 28 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`deepseek.v3.2`](../../curation/models/amazon-bedrock/deepseek.v3.2.toml) | Both | — | — | 164K / 8K | — | — | 3 | cache activation, reasoning controls, tool support, exact context, exact output cap, parallel tools |
| [`global.amazon.ergo-1.0`](../../curation/models/amazon-bedrock/global.amazon.ergo-1.0.toml) | Both | — | Documented | 1048568 / 131072 | Auto | 5 levels | 2 | video input, parallel tools |
| [`minimax.minimax-m2.5`](../../curation/models/amazon-bedrock/minimax.minimax-m2.5.toml) | Both | — | — | 196K / 8K | — | — | 3 | cache activation, reasoning controls, tool support, exact context, exact output cap, parallel tools |
| [`mistral.devstral-2-123b`](../../curation/models/amazon-bedrock/mistral.devstral-2-123b.toml) | Both | — | — | 256K / 32K | — | — | 3 | cache activation, reasoning controls, tool support, exact context, exact output cap, parallel tools |
| [`mistral.mistral-large-3-675b-instruct`](../../curation/models/amazon-bedrock/mistral.mistral-large-3-675b-instruct.toml) | Both | — | — | 256K / 32K | Auto | — | 3 | reasoning controls, tool support, exact context, exact output cap, parallel tools |
| [`nvidia.nemotron-super-3-120b`](../../curation/models/amazon-bedrock/nvidia.nemotron-super-3-120b.toml) | Both | — | — | 256K / 32K | — | 4 levels | 3 | cache activation, tool support, exact context, exact output cap, parallel tools |
| [`openai.gpt-oss-120b-1:0`](../../curation/models/amazon-bedrock/openai.gpt-oss-120b-1-0.toml) | Both | — | — | 128000 / 16K | — | Default on, 3 levels | 3 | cache activation, tool support, exact output cap, structured output, parallel tools |
| [`openai.gpt-oss-20b-1:0`](../../curation/models/amazon-bedrock/openai.gpt-oss-20b-1-0.toml) | Both | — | — | 128000 / 16K | — | Default on, 3 levels | 3 | cache activation, tool support, exact output cap, parallel tools |
| [`qwen.qwen3-coder-480b-a35b-v1:0`](../../curation/models/amazon-bedrock/qwen.qwen3-coder-480b-a35b-v1-0.toml) | Both | — | Documented | 256K / 16K | — | — | 3 | cache activation, reasoning controls, exact context, exact output cap, parallel tools |
| [`us.moonshotai.kimi-k3`](../../curation/models/amazon-bedrock/us.moonshotai.kimi-k3.toml) | Both | — | Documented | 1M / — | Auto + explicit ≥256 | Default max, 6 levels | 3 | exact context, no output constraint on file, parallel tools |
| [`us.moonshotai.kimi-k3.1`](../../curation/models/amazon-bedrock/us.moonshotai.kimi-k3.1.toml) | Both | — | Documented | 1M / — | Auto + explicit ≥256 | Default max, 6 levels | 3 | exact context, no output constraint on file, parallel tools |
| [`us.xai.grok-4.7`](../../curation/models/amazon-bedrock/us.xai.grok-4.7.toml) | Both | — | Documented | 524288 / shared | Auto | Default high, 4 levels | 3 | exact output cap, parallel tools |
| [`us.zai.glm-5.3`](../../curation/models/amazon-bedrock/us.zai.glm-5.3.toml) | Both | — | Documented | 1M / 128K | Auto + explicit ≥1024 | Default max, 5 levels | 3 | exact context, exact output cap, parallel tools |
| [`us.zai.glm-5.4`](../../curation/models/amazon-bedrock/us.zai.glm-5.4.toml) | Both | — | Documented | 1M / 128K | Auto + explicit ≥1024 | Default max, 3 levels | 3 | exact context, exact output cap, parallel tools |
| [`qwen.qwen3-coder-next`](../../curation/models/amazon-bedrock/qwen.qwen3-coder-next.toml) · mantle-chat | Both | — | Documented | 256K / 16K | — | — | 1 | cache activation, reasoning controls, exact context, exact output cap, structured output, parallel tools |
| [`google.gemma-4-26b-a4b`](../../curation/models/amazon-bedrock/google.gemma-4-26b-a4b.toml) · mantle-openai-chat | Both | — | Documented | 256K / — | Auto | effort forwarded | 3 | exact context, no output constraint on file, structured output |
| [`google.gemma-4-31b`](../../curation/models/amazon-bedrock/google.gemma-4-31b.toml) · mantle-openai-chat | Both | — | Documented | 256K / — | Auto | effort forwarded | 3 | exact context, no output constraint on file, structured output |
| [`us.anthropic.claude-fable-5-2`](../../curation/models/amazon-bedrock/us.anthropic.claude-fable-5-2.toml) · messages | Both | — | Documented | 1M / 128K | Explicit ≥512 | Default high, 5 levels | 2 | exact context, exact output cap, parallel tools |
| [`us.anthropic.claude-haiku-5-5`](../../curation/models/amazon-bedrock/us.anthropic.claude-haiku-5-5.toml) · messages | Both | — | Documented | 1M / 128K | Explicit ≥512 | Default medium, 5 levels, toggle | 4 | exact context, exact output cap, parallel tools |
| [`us.anthropic.claude-opus-5-5`](../../curation/models/amazon-bedrock/us.anthropic.claude-opus-5-5.toml) · messages | Both | — | Documented | 1M / 128K | Explicit ≥512 | Default medium, 5 levels | 2 | exact context, exact output cap, parallel tools |
| [`us.anthropic.claude-sonnet-5-5`](../../curation/models/amazon-bedrock/us.anthropic.claude-sonnet-5-5.toml) · messages | Both | — | Documented | 1M / 128K | Explicit ≥512 | Default high, 5 levels | 2 | exact context, exact output cap, parallel tools |
| [`global.openai.gpt-6.3-astra`](../../curation/models/amazon-bedrock/global.openai.gpt-6.3-astra.toml) · responses | Both | — | Documented | 1050000 / 130000 | Auto + explicit ≥1024 | effort forwarded | 2 | parallel tools |
| [`us.openai.gpt-5.6-terra`](../../curation/models/amazon-bedrock/us.openai.gpt-5.6-terra.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | effort forwarded | 2 | parallel tools |
| [`us.openai.gpt-6-astra`](../../curation/models/amazon-bedrock/us.openai.gpt-6-astra.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | effort forwarded | 4 | parallel tools |
| [`us.openai.gpt-6-luna`](../../curation/models/amazon-bedrock/us.openai.gpt-6-luna.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | 6 levels | 2 | parallel tools |
| [`us.openai.gpt-6-sol`](../../curation/models/amazon-bedrock/us.openai.gpt-6-sol.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | 6 levels | 2 | parallel tools |
| [`us.openai.gpt-6.1-sol`](../../curation/models/amazon-bedrock/us.openai.gpt-6.1-sol.toml) · responses | Both | — | Documented | 1M / 131072 | Auto + explicit ≥1024 | effort forwarded | 4 | exact context, parallel tools |
| [`us.openai.gpt-6.3-astra`](../../curation/models/amazon-bedrock/us.openai.gpt-6.3-astra.toml) · responses | Both | — | Documented | 1050000 / 130000 | Auto + explicit ≥1024 | effort forwarded | 2 | parallel tools |

### Anthropic (8 of 8 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`claude-fable-5`](../../curation/models/anthropic/claude-fable-5.toml) | Both | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 | Default high, 5 levels | 1 | — |
| [`claude-fable-5-1`](../../curation/models/anthropic/claude-fable-5-1.toml) | Both | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 | Default high, 5 levels | 1 | — |
| [`claude-fable-5-2`](../../curation/models/anthropic/claude-fable-5-2.toml) | Both | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 | Default high, 5 levels | 1 | — |
| [`claude-haiku-5-5`](../../curation/models/anthropic/claude-haiku-5-5.toml) | Both | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 | Default medium, 5 levels, toggle | 2 | — |
| [`claude-opus-5`](../../curation/models/anthropic/claude-opus-5.toml) | Both | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 | Default high, 5 levels, toggle | 1 | — |
| [`claude-opus-5-5`](../../curation/models/anthropic/claude-opus-5-5.toml) | Both | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 | Default medium, 5 levels | 1 | — |
| [`claude-sonnet-5`](../../curation/models/anthropic/claude-sonnet-5.toml) | Both | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥1024 | Default high, 5 levels, toggle | 1 | — |
| [`claude-sonnet-5-5`](../../curation/models/anthropic/claude-sonnet-5-5.toml) | Both | — | Documented | 1000000 / 128000 | Auto + explicit opt-in ≥512 | Default high, 5 levels | 1 | — |

### DeepInfra (13 of 13 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`MiniMaxAI/MiniMax-M3`](../../curation/models/deepinfra/minimaxai-minimax-m3.toml) | Both | — | Reported | 524288 / 131072 | Auto | Default on, effort forwarded | 2 | audio input |
| [`Qwen/Qwen3.8-27B`](../../curation/models/deepinfra/qwen-qwen3.8-27b.toml) | Both | — | Reported | 262144 / — | Auto | Default on, 3 levels, toggle | 4 | no output constraint on file, audio input |
| [`Qwen/Qwen4-35B-A3B`](../../curation/models/deepinfra/qwen-qwen4-35b-a3b.toml) | Both | — | Documented | 1048576 / — | Auto | 4 levels | 1 | no output constraint on file, audio input |
| [`deepseek-ai/DeepSeek-V4-Pro`](../../curation/models/deepinfra/deepseek-ai-deepseek-v4-pro.toml) | Both | — | Reported | 1048576 / 393216 | Auto | toggle | 3 | image input, audio input, video input |
| [`deepseek-ai/DeepSeek-V4.1-Flash`](../../curation/models/deepinfra/deepseek-ai-deepseek-v4.1-flash.toml) | Both | — | Reported | 1048576 / 393216 | Auto | toggle | 4 | audio input, video input |
| [`deepseek-ai/DeepSeek-V4.1-Flash-1214`](../../curation/models/deepinfra/deepseek-ai-deepseek-v4.1-flash-1214.toml) | Both | — | Documented | 1048576 / 393216 | Auto | Default high, 4 levels | 2 | audio input, video input |
| [`google/gemma-4-31B-it`](../../curation/models/deepinfra/google-gemma-4-31b-it.toml) | Both | — | Reported | 262144 / — | Auto | toggle | 3 | no output constraint on file |
| [`inclusionAI/Ling-3.2-flash`](../../curation/models/deepinfra/inclusionai-ling-3.2-flash.toml) | Both | — | Documented | 262144 / — | Auto | 1 levels | 1 | no output constraint on file, audio input |
| [`moonshotai/Kimi-K3.1-Pro`](../../curation/models/deepinfra/moonshotai-kimi-k3.1-pro.toml) | Both | — | Documented | 1048576 / 943718 | Auto | 7 levels, toggle | 4 | audio input, video input |
| [`nvidia/NVIDIA-Nemotron-3-Super-120B-A12B`](../../curation/models/deepinfra/nvidia-nvidia-nemotron-3-super-120b-a12b.toml) | Both | — | Reported | 262144 / — | Auto | Default on, effort forwarded | 3 | no output constraint on file, image input, audio input, video input |
| [`nvidia/NVIDIA-Nemotron-3.5-Super-VL`](../../curation/models/deepinfra/nvidia-nvidia-nemotron-3.5-super-vl.toml) | Both | — | Reported | 262144 / — | Auto | Default on, effort forwarded | 1 hidden | no output constraint on file, audio input |
| [`openai/gpt-oss-120b`](../../curation/models/deepinfra/openai-gpt-oss-120b.toml) | Both | — | Reported | 131072 / 131072 | Auto | 3 levels | 1 hidden | image input, audio input, video input |
| [`zai-org/GLM-5.3-Flash`](../../curation/models/deepinfra/zai-org-glm-5.3-flash.toml) | Both | — | Reported | 1048576 / 1048576 | Auto | Default on, effort forwarded | 1 hidden | audio input |

### DeepSeek (2 of 2 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`deepseek-flash`](../../curation/models/deepseek/deepseek-flash.toml) | Both | — | Documented | 1048576 / 393216 | Auto | Default high, 4 levels, toggle | 2 | parallel tools |
| [`deepseek-v4-pro`](../../curation/models/deepseek/deepseek-v4-pro.toml) | Both | — | Documented | 1048576 / 393216 | Auto | Default high, 4 levels, toggle | 2 | parallel tools |

### EVREN (5 of 5 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`deepseek-v4.1-flash`](../../curation/models/evren/deepseek-v4.1-flash.toml) | Both | Tested | Tested | 1048576 / 65536 | Auto | toggle, effort forwarded | 2 | audio input, parallel tools |
| [`gemma-4-31b`](../../curation/models/evren/gemma-4-31b.toml) | Both | Tested | Tested | 262144 / 16384 | Auto | toggle | 2 | audio input, parallel tools |
| [`glm-5.3`](../../curation/models/evren/glm-5.3.toml) | Both | Tested | Reported | 524288 / 16384 | Auto | toggle, effort forwarded | 2 | audio input, parallel tools |
| [`qwen3-vl-30b`](../../curation/models/evren/qwen3-vl-30b.toml) | Both | Tested | Tested | 262144 / 16384 | Auto | Unsupported | 2 | audio input, parallel tools |
| [`qwen3.8-flash-next`](../../curation/models/evren/qwen3.8-flash-next.toml) | Both | Tested | Tested | 262144 / 16384 | Auto | toggle, effort forwarded | 2 | audio input, parallel tools |

### Fireworks AI (6 of 7 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`accounts/fireworks/models/deepseek-v4p1-flash`](../../curation/models/fireworks-ai/accounts-fireworks-models-deepseek-v4p1-flash.toml) | Both | — | Documented | 1040K / 1040K | Auto | Default high, 4 levels, budget, range | 3 | exact context, exact output cap, structured output, audio input, video input |
| [`accounts/fireworks/models/deepseek-v4p1-flash-1214`](../../curation/models/fireworks-ai/accounts-fireworks-models-deepseek-v4p1-flash-1214.toml) | Both | — | Documented | 1048576 / — | Auto | Default high, 4 levels, budget, range | 2 | no output constraint on file, structured output, audio input, video input |
| [`accounts/fireworks/models/glm-5p3`](../../curation/models/fireworks-ai/accounts-fireworks-models-glm-5p3.toml) | Both | — | Documented | 1040K / 1040K | Auto | — | 5 | reasoning controls, exact context, exact output cap, structured output, audio input, video input |
| [`accounts/fireworks/models/gpt-oss-120b`](../../curation/models/fireworks-ai/accounts-fireworks-models-gpt-oss-120b.toml) | Draft only | — | Documented | 131K / — | Auto | Default medium, 3 levels | — | exact context, no output constraint on file, streaming declaration, audio input, video input, parallel tools, price observation |
| [`accounts/fireworks/models/kimi-k3p1-pro`](../../curation/models/fireworks-ai/accounts-fireworks-models-kimi-k3p1-pro.toml) | Both | — | Documented | 1040K / — | Auto | — | 3 | reasoning controls, exact context, no output constraint on file, structured output, audio input, video input |
| [`accounts/fireworks/models/minimax-m3p1-flash`](../../curation/models/fireworks-ai/accounts-fireworks-models-minimax-m3p1-flash.toml) | Browser only | — | Documented | 1040K / — | Auto | Always on | 2 | reasoning controls, exact context, no output constraint on file, structured output, audio input, video input |
| [`accounts/fireworks/models/minimax-m4`](../../curation/models/fireworks-ai/accounts-fireworks-models-minimax-m4.toml) | Browser only | — | Documented | 1040K / — | Auto | — | 2 | reasoning controls, exact context, no output constraint on file, structured output, audio input, video input |

### Google Gemini API (8 of 8 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`gemini-3.1-flash-lite`](../../curation/models/gemini/gemini-3.1-flash-lite.toml) | Both | — | Documented | 1048576 / 65536 | Auto + explicit | Default minimal, 4 levels | 1 | — |
| [`gemini-3.5-flash-lite`](../../curation/models/gemini/gemini-3.5-flash-lite.toml) | Both | — | Documented | 1048576 / 65536 | Auto + explicit | Default minimal, 4 levels | 1 | — |
| [`gemini-3.6-flash`](../../curation/models/gemini/gemini-3.6-flash.toml) | Both | — | Documented | 1048576 / 65536 | Auto + explicit ≥4096 | Default medium, 4 levels | 2 | — |
| [`gemini-3.8-flash`](../../curation/models/gemini/gemini-3.8-flash.toml) | Both | — | Documented | 1048576 / 65536 | Auto + explicit ≥4096 | Default medium, 3 levels | 2 | — |
| [`gemini-4-carbon`](../../curation/models/gemini/gemini-4-carbon.toml) | Both | — | Documented | 1048576 / 65536 | Auto ≥4096 | Default medium, 3 levels | 1 | — |
| [`gemini-4-hydrogen`](../../curation/models/gemini/gemini-4-hydrogen.toml) | Both | — | Documented | 1048576 / 65536 | Auto ≥4096 | Default high, 4 levels | 1 | — |
| [`gemini-4-neon`](../../curation/models/gemini/gemini-4-neon.toml) | Both | — | Documented | 1048576 / 65536 | Auto ≥4096 | Default high, 4 levels | 1 | — |
| [`gemini-helium`](../../curation/models/gemini/gemini-helium.toml) | Browser only | — | Documented | 1048576 / shared (default 65536) | Auto ≥4096 | Default high, 5 levels | 1 | exact output cap |

### Meta Model API (6 of 6 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`muse-ember-1.0`](../../curation/models/meta/muse-ember-1.0.toml) | Both | — | Documented | 1048576 / 524288 | Auto | Default max, 6 levels | 2 | parallel tools |
| [`muse-ember-1.1`](../../curation/models/meta/muse-ember-1.1.toml) | Both | — | Documented | 1048576 / 524288 | Auto | Default max, 6 levels | 1 | parallel tools |
| [`muse-spark-1.1`](../../curation/models/meta/muse-spark-1.1.toml) | Both | — | Documented | 1048576 / — | Auto | Default high, 5 levels | 1 | no output constraint on file, parallel tools |
| [`muse-spark-1.2`](../../curation/models/meta/muse-spark-1.2.toml) | Both | — | Documented | 1048576 / — | Auto | Default high, 5 levels | 1 | no output constraint on file, parallel tools |
| [`muse-spark-1.3`](../../curation/models/meta/muse-spark-1.3.toml) | Both | — | Documented | 1048576 / 131072 | Auto | Default high, 6 levels | 1 | parallel tools |
| [`muse-wonder-1.0`](../../curation/models/meta/muse-wonder-1.0.toml) | Both | — | Documented | 1048576 / — | Auto | Default max, 6 levels | 1 | no output constraint on file, parallel tools |

### MiniMax (5 of 5 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`DeepSeek-Flash`](../../curation/models/minimax/deepseek-flash.toml) | Both | — | Documented | 1000000 / 384K | Auto | Default high, 6 levels, toggle | 2 | exact output cap, structured output, parallel tools |
| [`MiniMax-M3`](../../curation/models/minimax/minimax-m3.toml) | Both | — | Documented | 1000000 / 512K | Auto | Default off, toggle | 2 | exact output cap, structured output, parallel tools |
| [`MiniMax-M3.1-Flash`](../../curation/models/minimax/minimax-m3.1-flash.toml) | Both | — | Documented | 1000000 / 512K | Auto | Default max, 5 levels | 1 | exact output cap, structured output, parallel tools |
| [`MiniMax-M4`](../../curation/models/minimax/minimax-m4.toml) | Both | — | Documented | 1000000 / 256K | Auto | Default max, 5 levels | 1 | exact output cap, structured output, parallel tools |
| [`MiniMax-M4-Highspeed`](../../curation/models/minimax/minimax-m4-highspeed.toml) | Both | — | Documented | 1000000 / 256K | Auto | Default max, 5 levels | 1 | exact output cap, structured output, parallel tools |

### Moonshot AI (Kimi API) (3 of 3 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`kimi-k3`](../../curation/models/moonshotai/kimi-k3.toml) | Both | — | Documented | 1048576 / 1048576 | Auto + explicit | Default max, 3 levels | 2 | — |
| [`kimi-k3.1-pro`](../../curation/models/moonshotai/kimi-k3.1-pro.toml) | Both | — | Documented | 1048576 / 1048576 | Auto + explicit | Default max, 3 levels | 2 | — |
| [`kimi-k3.1-pro-highspeed`](../../curation/models/moonshotai/kimi-k3.1-pro-highspeed.toml) | Both | — | Documented | 1048576 / 1048576 | Auto + explicit | Default max, 3 levels | 2 | video input |

### NVIDIA NIM (3 of 4 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`nvidia/nemotron-3-super-120b-a12b`](../../curation/models/nvidia/nvidia-nemotron-3-super-120b-a12b.toml) | Draft only | — | — | — / — | — | — | — | cache activation, reasoning controls, tool support, exact context, no output constraint on file, streaming declaration, structured output, image input, audio input, video input, parallel tools, price observation |
| [`nvidia/nemotron-3-ultra-550b-a55b`](../../curation/models/nvidia/nvidia-nemotron-3-ultra-550b-a55b.toml) | Both | — | — | 1048576 / 32768 | — | Default high, 3 levels, budget | — | cache activation, tool support, structured output, parallel tools, price observation |
| [`nvidia/nemotron-3.5-lightning-30b-a3b`](../../curation/models/nvidia/nvidia-nemotron-3.5-lightning-30b-a3b.toml) | Both | — | — | 1048576 / 32768 | — | budget | — | cache activation, tool support, structured output, parallel tools, price observation |
| [`nvidia/nemotron-3.5-super-vl-120b-a12b`](../../curation/models/nvidia/nvidia-nemotron-3.5-super-vl-120b-a12b.toml) | Both | — | Documented | 262144 / 131072 | — | Default high, 3 levels | — | cache activation, price observation |

### OpenAI (13 of 13 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`gpt-5.4-mini`](../../curation/models/openai/gpt-5.4-mini.toml) · responses | Both | — | Documented | 400000 / 128000 | Auto | Default none, 5 levels | 1 | — |
| [`gpt-5.5`](../../curation/models/openai/gpt-5.5.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto | Default medium, 5 levels | 2 | — |
| [`gpt-5.6-luna`](../../curation/models/openai/gpt-5.6-luna.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | Default medium, 6 levels | 2 | — |
| [`gpt-5.6-sol`](../../curation/models/openai/gpt-5.6-sol.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | Default medium, 6 levels | 2 | — |
| [`gpt-5.6-terra`](../../curation/models/openai/gpt-5.6-terra.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | Default medium, 6 levels | 2 | — |
| [`gpt-6-astra`](../../curation/models/openai/gpt-6-astra.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | 5 levels | 2 | — |
| [`gpt-6-luna`](../../curation/models/openai/gpt-6-luna.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | Default medium, 6 levels | 2 | — |
| [`gpt-6-sol`](../../curation/models/openai/gpt-6-sol.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | Default medium, 6 levels | 2 | — |
| [`gpt-6.1-sol`](../../curation/models/openai/gpt-6.1-sol.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | Default medium, 5 levels | 2 | — |
| [`gpt-6.1-terra`](../../curation/models/openai/gpt-6.1-terra.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | Default medium, 6 levels | 2 | — |
| [`gpt-6.2-astra`](../../curation/models/openai/gpt-6.2-astra.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | 5 levels | 2 | — |
| [`gpt-6.2-sol`](../../curation/models/openai/gpt-6.2-sol.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | 5 levels | 2 | — |
| [`gpt-6.3-astra`](../../curation/models/openai/gpt-6.3-astra.toml) · responses | Both | — | Documented | 1050000 / 128000 | Auto + explicit ≥1024 | 5 levels | 2 | — |

### OpenRouter (10 of 48 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`amazon/ergo-1.0`](../../curation/models/openrouter/amazon-ergo-1.0.toml) | Draft only | — | Reported | 1048576 / 131072 | Auto reported | Always on, No effort selector | 2 | — |
| [`amazon/nova-2-lite-v1`](../../curation/models/openrouter/amazon-nova-2-lite-v1.toml) | Draft only | — | Reported | 1000000 / 65535 | — | No effort selector | 1 | cache activation, structured output, parallel tools |
| [`anthropic/claude-fable-5.2`](../../curation/models/openrouter/anthropic-claude-fable-5.2.toml) | Draft only | — | Reported | 1000000 / 128000 | Auto + explicit opt-in | Default high, 5 levels | 1 | parallel tools |
| [`anthropic/claude-haiku-5.5`](../../curation/models/openrouter/anthropic-claude-haiku-5.5.toml) | Draft only | — | Reported | 1000000 / 128000 | Auto + explicit opt-in ≥512 | Default medium, 6 levels | 3 | parallel tools |
| [`anthropic/claude-opus-5.5`](../../curation/models/openrouter/anthropic-claude-opus-5.5.toml) | Draft only | — | Reported | 1000000 / 128000 | Auto + explicit opt-in ≥512 | Default high, 5 levels | 1 | parallel tools |
| [`anthropic/claude-sonnet-5.5`](../../curation/models/openrouter/anthropic-claude-sonnet-5.5.toml) | Draft only | — | Reported | 1000000 / 128000 | Auto + explicit opt-in ≥512 | Default high, 5 levels | 1 | parallel tools |
| [`deepseek/deepseek-v4-pro`](../../curation/models/openrouter/deepseek-deepseek-v4-pro.toml) | Draft only | — | Reported | 1048576 / 393216 | Auto reported | Default high, 3 levels | 4 | parallel tools |
| [`deepseek/deepseek-v4.1-flash`](../../curation/models/openrouter/deepseek-deepseek-v4.1-flash.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto reported | Default high, 4 levels | 2 | — |
| [`deepseek/deepseek-v4.1-flash-1214`](../../curation/models/openrouter/deepseek-deepseek-v4.1-flash-1214.toml) | Both | — | Reported | 1048576 / 943718 (setup 393216) | Auto reported | Default high, 4 levels | 4 | — |
| [`deepseek/deepseek-v4.1-flash-1214:tee`](../../curation/models/openrouter/deepseek-deepseek-v4.1-flash-1214-tee.toml) | Browser only | — | Reported | 1048576 / 393216 | Auto reported | Default high, 4 levels | 1 | parallel tools |
| [`google/gemini-4-carbon`](../../curation/models/openrouter/google-gemini-4-carbon.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto + explicit | Default medium, 3 levels | 2 | parallel tools |
| [`google/gemini-4-hydrogen`](../../curation/models/openrouter/google-gemini-4-hydrogen.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto + explicit | Default medium, 4 levels | 2 | parallel tools |
| [`google/gemini-4-neon`](../../curation/models/openrouter/google-gemini-4-neon.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto + explicit | Default medium, 4 levels | 2 | parallel tools |
| [`google/gemini-helium`](../../curation/models/openrouter/google-gemini-helium.toml) | Browser only | — | Reported | 1048576 / 65536 | Auto + explicit | Default medium, 5 levels | 1 | parallel tools |
| [`google/gemma-4-31b-it`](../../curation/models/openrouter/google-gemma-4-31b-it.toml) | Draft only | — | Reported | 262144 / 16384 | 18/24 auto | Default off, No effort selector | 1 | parallel tools |
| [`juice/juice-1`](../../curation/models/openrouter/juice-juice-1.toml) | Both | — | — | 32000 / 28800 | — | No parameter listed | 2 | cache activation, tool support, structured output, parallel tools |
| [`meta-llama/llama-4-maverick`](../../curation/models/openrouter/meta-llama-llama-4-maverick.toml) | Draft only | — | Reported | 524288 / 32768 | Auto reported | No parameter listed | 1 | parallel tools |
| [`meta/muse-ember-1.1`](../../curation/models/openrouter/meta-muse-ember-1.1.toml) | Browser only | — | Reported | 1048576 / 943718 | Auto reported | Default max, 6 levels | 1 | parallel tools |
| [`meta/muse-ember-1.1:free`](../../curation/models/openrouter/meta-muse-ember-1.1-free.toml) | Setup only | — | Reported | 1048576 / 524288 | — | 6 levels | 1 | cache activation, streaming declaration, parallel tools |
| [`meta/muse-spark-1.3`](../../curation/models/openrouter/meta-muse-spark-1.3.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto reported | Default medium, 6 levels | 1 | parallel tools |
| [`meta/muse-wonder`](../../curation/models/openrouter/meta-muse-wonder.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto reported | Default medium, 6 levels | 1 | parallel tools |
| [`minimax/minimax-m3.1-flash`](../../curation/models/openrouter/minimax-minimax-m3.1-flash.toml) | Draft only | — | Reported | 1048576 / 524288 | Auto reported | Default max, 5 levels | 6 | — |
| [`minimax/minimax-m4`](../../curation/models/openrouter/minimax-minimax-m4.toml) | Draft only | — | Reported | 1048576 / 524288 | Auto reported | Default max, 5 levels | 1 | parallel tools |
| [`mistralai/mistral-5-flash`](../../curation/models/openrouter/mistralai-mistral-5-flash.toml) | Browser only | — | Reported | 1048576 / 262144 | Auto reported | Default high, 3 levels | 2 | parallel tools |
| [`mistralai/mistral-5-nano`](../../curation/models/openrouter/mistralai-mistral-5-nano.toml) | Browser only | — | Reported | 1048576 / 262144 | Auto reported | Default high, 3 levels | 2 | parallel tools |
| [`mistralai/mistral-large-4-0`](../../curation/models/openrouter/mistralai-mistral-large-4-0.toml) | Draft only | — | Reported | 1048576 / 262144 | Auto reported | Default high, 2 levels | 1 | parallel tools |
| [`moonshotai/kimi-k3.1-pro`](../../curation/models/openrouter/moonshotai-kimi-k3.1-pro.toml) | Draft only | — | Reported | 1048576 / 693000 | Auto | Default max, 4 levels | 2 | — |
| [`nex-agi/nex-ic`](../../curation/models/openrouter/nex-agi-nex-ic.toml) | Browser only | — | Reported | 262144 / 235929 | Auto reported | No effort selector | 1 | parallel tools |
| [`nvidia/nemotron-3-super-120b-a12b`](../../curation/models/openrouter/nvidia-nemotron-3-super-120b-a12b.toml) | Draft only | — | Reported | 262144 / 16384 | — | Default medium, 3 levels, budget | 1 | cache activation, parallel tools |
| [`nvidia/nemotron-3.5-lightning`](../../curation/models/openrouter/nvidia-nemotron-3.5-lightning.toml) | Draft only | — | Reported | 262144 / 65536 | Auto reported | No effort selector | 3 | parallel tools |
| [`nvidia/nemotron-3.5-super-vl`](../../curation/models/openrouter/nvidia-nemotron-3.5-super-vl.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto reported | No effort selector | 1 | parallel tools |
| [`openai/gpt-6-luna`](../../curation/models/openrouter/openai-gpt-6-luna.toml) | Draft only | — | Reported | 1050000 / 128000 | Auto + explicit ≥1024 | Default medium, 6 levels | 3 | parallel tools |
| [`openai/gpt-6.1-terra`](../../curation/models/openrouter/openai-gpt-6.1-terra.toml) | Draft only | — | Reported | 1050000 / 128000 | Auto + explicit ≥1024 | Default medium, 6 levels | 3 | parallel tools |
| [`openai/gpt-6.2-astra`](../../curation/models/openrouter/openai-gpt-6.2-astra.toml) | Draft only | — | Reported | 1050000 / 128000 | Auto + explicit ≥1024 | Default medium, 5 levels | 3 | parallel tools |
| [`openai/gpt-6.2-sol`](../../curation/models/openrouter/openai-gpt-6.2-sol.toml) | Draft only | — | Reported | 1050000 / 128000 | Auto + explicit ≥1024 | Default medium, 5 levels | 3 | parallel tools |
| [`openai/gpt-6.3-astra`](../../curation/models/openrouter/openai-gpt-6.3-astra.toml) | Both | — | Reported | 1050000 / 128000 | Auto + explicit ≥1024 | Default medium, 5 levels | 2 | parallel tools |
| [`qwen/qwen3-coder-next`](../../curation/models/openrouter/qwen-qwen3-coder-next.toml) | Draft only | — | Reported | 262144 / 235929 | Auto reported | No parameter listed | 1 | parallel tools |
| [`qwen/qwen3.8-flash`](../../curation/models/openrouter/qwen-qwen3.8-flash.toml) | Draft only | — | Reported | 1000000 / 131072 | — | Default on, budget, No effort selector | 2 | cache activation, parallel tools |
| [`qwen/qwen3.8-flash-next`](../../curation/models/openrouter/qwen-qwen3.8-flash-next.toml) | Setup only | — | — | 262144 / 32768 | — | Reported | 1 | cache activation, reasoning controls, tool support, streaming declaration, audio input, parallel tools |
| [`qwen/qwen4-35b-a3b`](../../curation/models/openrouter/qwen-qwen4-35b-a3b.toml) | Both | — | Reported | 1048576 / 65536 | 16/18 auto | Default high, 4 levels | 3 | parallel tools |
| [`qwen/qwen4-max`](../../curation/models/openrouter/qwen-qwen4-max.toml) | Draft only | — | Reported | 1000000 / 131072 | — | Default high, 4 levels | 1 | cache activation, parallel tools |
| [`tencent/hy4`](../../curation/models/openrouter/tencent-hy4.toml) | Draft only | — | Reported | 1048576 / 65536 | Auto reported | Default high, 3 levels | 2 | parallel tools |
| [`x-ai/grok-4.7`](../../curation/models/openrouter/x-ai-grok-4.7.toml) | Draft only | — | Reported | 500000 / 450000 | Auto | Default high, 4 levels | 3 | parallel tools |
| [`xiaomi/mimo-v2.6-flash`](../../curation/models/openrouter/xiaomi-mimo-v2.6-flash.toml) | Draft only | — | Reported | 1048576 / 131072 | Auto reported | No effort selector | 1 | parallel tools |
| [`xiaomi/mimo-v2.6-pro`](../../curation/models/openrouter/xiaomi-mimo-v2.6-pro.toml) | Draft only | — | Reported | 1048576 / 131072 | Auto reported | No effort selector | 1 | parallel tools |
| [`z-ai/glm-5.3`](../../curation/models/openrouter/z-ai-glm-5.3.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto | Default max, 3 levels | 1 | — |
| [`z-ai/glm-5.3-flash`](../../curation/models/openrouter/z-ai-glm-5.3-flash.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto reported | Default max, 3 levels | 4 | — |
| [`z-ai/glm-5.4`](../../curation/models/openrouter/z-ai-glm-5.4.toml) | Draft only | — | Reported | 1048576 / 943718 | Auto | Default max, 3 levels | 1 | parallel tools |

### SubQ (1 of 1 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`subq-savant-1.4`](../../curation/models/subq/subq-savant-1.4.toml) | Both | — | Documented | 4000000 / shared | Auto | Default high, 3 levels | 2 | exact output cap, audio input, video input, parallel tools |

### Tencent Cloud TokenHub (Singapore) (5 of 5 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`deepseek-v4.1-flash-1214`](../../curation/models/tencent-tokenhub/deepseek-v4.1-flash-1214.toml) | Browser only | — | Documented | 1M / 384K | — | 4 levels, toggle | 2 | cache activation, exact context, exact output cap, audio input, video input, parallel tools |
| [`deepseek/deepseek-flash`](../../curation/models/tencent-tokenhub/deepseek-deepseek-flash.toml) | Both | — | Documented | 1M / 384K | — | 4 levels, toggle | 2 | cache activation, exact context, exact output cap, audio input, video input, parallel tools |
| [`hy4`](../../curation/models/tencent-tokenhub/hy4.toml) | Both | — | Documented | 1024K / 64K | Auto | 2 levels, toggle | 2 | exact context, exact output cap, audio input, video input, parallel tools |
| [`hy4-flash`](../../curation/models/tencent-tokenhub/hy4-flash.toml) | Both | — | Documented | 1024K / 64K | Auto | 2 levels, toggle | 1 | exact context, exact output cap, audio input, video input, parallel tools |
| [`minimax-m4-highspeed`](../../curation/models/tencent-tokenhub/minimax-m4-highspeed.toml) | Both | — | Documented | 1M / 256K | — | No effort selector | 1 | cache activation, exact context, exact output cap, structured output, audio input, parallel tools |

### Together AI (15 of 17 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`MiniMaxAI/MiniMax-M3.1-Flash`](../../curation/models/togetherai/minimaxai-minimax-m3.1-flash.toml) | Both | — | Documented | 1048576 / shared | Auto | Default on, toggle | 1 | exact output cap, image input, audio input, video input, parallel tools |
| [`Qwen/Qwen3.8-Flash`](../../curation/models/togetherai/qwen-qwen3.8-flash.toml) | Setup only | — | Documented | 1000000 / shared | Auto | 3 levels | 1 | exact output cap, audio input, video input, parallel tools |
| [`Qwen/Qwen4-Max`](../../curation/models/togetherai/qwen-qwen4-max.toml) | Setup only | — | Documented | 1000000 / shared | Auto | Default on | 1 | reasoning controls, exact output cap, audio input, video input, parallel tools |
| [`deepseek-ai/DeepSeek-V4.1-Flash`](../../curation/models/togetherai/deepseek-ai-deepseek-v4.1-flash.toml) | Both | — | Documented | 1000000 / shared | Auto | range | 1 | exact output cap, audio input, video input, parallel tools |
| [`deepseek-ai/DeepSeek-V4.1-Flash-1017-spot`](../../curation/models/togetherai/deepseek-ai-deepseek-v4.1-flash-1017-spot.toml) | Both | — | Documented | 1000000 / shared | Auto | — | 1 | reasoning controls, exact output cap, image input, audio input, video input, parallel tools |
| [`deepseek-ai/DeepSeek-V4.1-Flash-1214`](../../curation/models/togetherai/deepseek-ai-deepseek-v4.1-flash-1214.toml) | Browser only | — | Documented | 1000000 / shared | Auto | Default on, 3 levels, toggle, range | 1 | exact output cap, audio input, video input |
| [`deepseek-ai/DeepSeek-V4.1-Flash-1214-fast`](../../curation/models/togetherai/deepseek-ai-deepseek-v4.1-flash-1214-fast.toml) | Browser only | — | Documented | 1000000 / shared | Auto | — | 1 | reasoning controls, exact output cap, image input, audio input, video input, parallel tools |
| [`deepseek-ai/DeepSeek-V4.1-Flash-1214-spot`](../../curation/models/togetherai/deepseek-ai-deepseek-v4.1-flash-1214-spot.toml) | Browser only | — | — | 1048576 / shared | Auto | — | 1 | reasoning controls, tool support, exact output cap, structured output, image input, audio input, video input, parallel tools |
| [`meta-models/Muse-Glimmer-30B`](../../curation/models/togetherai/meta-models-muse-glimmer-30b.toml) | Both | — | Documented | 131072 / shared | Auto | — | 1 | reasoning controls, exact output cap, image input, audio input, video input, parallel tools |
| [`meta-models/Muse-Spark-Open-816B-A42B`](../../curation/models/togetherai/meta-models-muse-spark-open-816b-a42b.toml) | Both | — | Documented | 1048576 / shared | Auto | Reported | 1 | reasoning controls, exact output cap, parallel tools |
| [`moonshotai/Kimi-K3`](../../curation/models/togetherai/moonshotai-kimi-k3.toml) | Both | — | Documented | 1048576 / shared | Auto | Default max, 4 levels, toggle | 1 | exact output cap, audio input, video input, parallel tools |
| [`moonshotai/Kimi-K3.1-Pro`](../../curation/models/togetherai/moonshotai-kimi-k3.1-pro.toml) | Both | — | Documented | 1048576 / shared | Auto | Reported | 1 | reasoning controls, exact output cap, audio input, video input, parallel tools |
| [`nvidia/NVIDIA-Nemotron-3.5-Super-VL`](../../curation/models/togetherai/nvidia-nvidia-nemotron-3.5-super-vl.toml) | Both | — | Documented | 262144 / shared | Auto | — | 1 | reasoning controls, exact output cap, audio input, video input, parallel tools |
| [`tencent/Hy4`](../../curation/models/togetherai/tencent-hy4.toml) | Both | — | Documented | 1048576 / shared | Auto | Default on, toggle | 1 | exact output cap, audio input, video input, parallel tools |
| [`thinkingmachines/Inkling-2-Small`](../../curation/models/togetherai/thinkingmachines-inkling-2-small.toml) | Both | — | Documented | 1048576 / shared | Auto | effort forwarded | 1 | exact output cap, audio input, video input, parallel tools |
| [`zai-org/GLM-5.3`](../../curation/models/togetherai/zai-org-glm-5.3.toml) | Both | — | Documented | 1048575 / shared | Auto | Default on, 4 levels | 1 | exact output cap, image input, audio input, video input, parallel tools |
| [`zai-org/GLM-5.3-Flash`](../../curation/models/togetherai/zai-org-glm-5.3-flash.toml) | Both | — | Documented | 1048575 / shared | Auto | 3 levels | 1 | exact output cap, image input, audio input, video input, parallel tools |

### xAI (Grok API) (6 of 6 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`grok-4.20-0309-non-reasoning`](../../curation/models/xai/grok-4.20-0309-non-reasoning.toml) | Both | — | Documented | 1000000 / — | Auto | Unsupported | 4 | no output constraint on file |
| [`grok-4.20-0309-reasoning`](../../curation/models/xai/grok-4.20-0309-reasoning.toml) | Both | — | Documented | 1000000 / — | Auto | No effort selector | 4 | no output constraint on file |
| [`grok-4.3`](../../curation/models/xai/grok-4.3.toml) | Both | — | Documented | 1000000 / — | Auto | Default low, 5 levels | 4 | no output constraint on file |
| [`grok-4.5`](../../curation/models/xai/grok-4.5.toml) | Both | — | Documented | 500000 / — | Auto | Default high, 4 levels | 4 | no output constraint on file |
| [`grok-4.6`](../../curation/models/xai/grok-4.6.toml) | Both | — | Documented | 500000 / — | Auto | Default high, 4 levels | 4 | no output constraint on file |
| [`grok-4.7`](../../curation/models/xai/grok-4.7.toml) | Both | — | Documented | 500000 / — | Auto | Default high, 4 levels | 4 | no output constraint on file |

### Xiaomi MiMo (3 of 3 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`mimo-v2.6-flash`](../../curation/models/xiaomi/mimo-v2.6-flash.toml) | Both | — | Documented | 1048576 / 131072 | Prefix hits | Default on, toggle | 2 | cache activation, parallel tools |
| [`mimo-v2.6-pro`](../../curation/models/xiaomi/mimo-v2.6-pro.toml) | Both | — | Documented | 1048576 / 131072 | Prefix hits | Default on, toggle | 2 | cache activation, parallel tools |
| [`mimo-v2.6-pro-ultraspeed`](../../curation/models/xiaomi/mimo-v2.6-pro-ultraspeed.toml) | Both | — | Documented | 1048576 / 131072 | Prefix hits | Default on, toggle | 2 | cache activation, parallel tools |

### Z.AI (5 of 5 selected)

| Model and route | Selection | Stream | Tools | Context / output | Cache | Reasoning | Price | Open fields |
|---|---|---|---|---|---|---|---:|---|
| [`glm-5.3`](../../curation/models/zai/glm-5.3.toml) | Both | — | Documented | 1M / 131072 | Auto | Default max, 3 levels | 1 | exact context, audio input, video input, parallel tools |
| [`glm-5.3-flash`](../../curation/models/zai/glm-5.3-flash.toml) | Both | — | Documented | 1M / 131072 | Auto | Default max, 3 levels | 1 | exact context, audio input, video input, parallel tools |
| [`glm-5.3-flashx`](../../curation/models/zai/glm-5.3-flashx.toml) | Both | — | Documented | 1M / 131072 | Auto | 3 levels | 1 | exact context, audio input, video input, parallel tools |
| [`glm-5.3-flashx-legal`](../../curation/models/zai/glm-5.3-flashx-legal.toml) | Browser only | — | Documented | 1M / 131072 | Auto | 3 levels | 1 | exact context, audio input, parallel tools |
| [`glm-5.4`](../../curation/models/zai/glm-5.4.toml) | Both | — | Documented | 1M / 131072 | Auto | Default max, 3 levels | 1 | exact context, audio input, video input, parallel tools |
