---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://docs.perplexity.ai/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://docs.perplexity.ai/llms.txt
> Use this file to discover all available pages before exploring further.

# Agent API Models

> Compare Agent API models, token pricing, supported service tiers, and provider documentation.

> [!NOTE]
>
> Looking for ranked web results instead of a generated answer? Use the Search API at `POST /search`. It takes no `model` parameter and bills per successful request, not per token. Start with the [Search API quickstart](https://docs.perplexity.ai/docs/search/quickstart.md).

## Available Models

The Agent API provides a unified interface to models from multiple providers with transparent token-based pricing.

Pricing rates are published per model and may differ from provider list prices. All charges are based on actual token consumption, and every API response includes exact token counts so you know your costs per request.

The **Service tiers** column lists optional non-default tiers. An em dash means the model uses default processing only.

A rate with a context-length range, such as `(≤272k)`, changes when the input is above that range. A single value applies at every context length.

**Cache write** is the rate for input tokens written to the prompt cache, billed instead of the input rate for those tokens. Where a table has no **Cache write** column or shows an em dash, written tokens bill at the input rate. See [Prompt Caching](https://docs.perplexity.ai/docs/agent-api/prompt-caching.md) to control what is written.

For information on AI content watermarking and detection under Article 50 of the EU AI Act, see [AI Content Marking & Detection](https://www.perplexity.ai/hub/legal/ai-content-marking-detection).

> [!TIP]
>
> Looking for pre-configured model setups? See [**Effort Levels**](https://docs.perplexity.ai/docs/agent-api/effort.md) — optimized for specific use cases.

> [tab] Anthropic
>
> > [card] Anthropic
> >
> > Claude Fable for demanding reasoning and long-horizon agentic work, Opus for long-running agentic coding and knowledge work, Sonnet for a balance of speed and intelligence, and Haiku for high-volume, latency-sensitive tasks.
>
> `anthropic/claude-opus-4-5` and `anthropic/claude-sonnet-4-5` are deprecated. They sunset on January 22, 2027, and are not available from that date. If you call one of these models, change to a different model before that date.
>
> | Model | Input (\$/1M) | Output (\$/1M) | Cache read (\$/1M) | Cache write (\$/1M) | Service tiers | Docs |
> | - | - | - | - | - | - | - |
> | `anthropic/claude-fable-5-2` | 8.00 | 40.00 | 0.20 | 10.00 | — | [Claude Fable 5.2](https://platform.claude.com/docs/en/about-claude/models/overview) |
> | `anthropic/claude-opus-5-6` | 4.00 | 20.00 | 0.20 | 5.00 | — | [Claude Opus 5.6](https://platform.claude.com/docs/en/models/opus-5-6/overview) |
> | `anthropic/claude-opus-5-5` | 4.00 | 20.00 | 0.20 | 5.00 | — | [Claude Opus 5.5](https://platform.claude.com/docs/en/about-claude/models/overview) |
> | `anthropic/claude-opus-5` | 5.00 | 25.00 | 0.50 | 6.25 | — | [Claude Opus 5](https://platform.claude.com/docs/en/about-claude/models/overview) |
> | `anthropic/claude-sonnet-5-6` | 2.00 | 10.00 | 0.10 | 2.50 | — | [Claude Sonnet 5.6](https://platform.claude.com/docs/en/models/sonnet-5-6/overview) |
> | `anthropic/claude-sonnet-5-5` | 2.00 | 10.00 | 0.10 | 2.50 | — | [Claude Sonnet 5.5](https://www.anthropic.com/claude-sonnet-5-5) |
> | `anthropic/claude-sonnet-5` | 2.00 | 10.00 | 0.20 | 2.50 | — | [Claude Sonnet 5](https://platform.claude.com/docs/en/about-claude/models/overview) |
> | `anthropic/claude-haiku-5-5` | 0.10 (≤100k) 0.50 (>100k) | 0.50 (≤100k) 2.50 (>100k) | 0.01 (≤100k) 0.05 (>100k) | 0.125 (≤100k) 0.625 (>100k) | — | [Claude Haiku 5.5](https://platform.claude.com/docs/en/about-claude/models/overview) |
> | `anthropic/claude-opus-4-8` | 5.00 | 25.00 | 0.50 | 6.25 | — | [Claude Opus 4.8](https://platform.claude.com/docs/en/about-claude/models/overview) |
> | `anthropic/claude-opus-4-7` | 5.00 | 25.00 | 0.50 | 6.25 | — | [Claude Opus 4.7](https://platform.claude.com/docs/en/about-claude/models/overview) |
> | `anthropic/claude-opus-4-6` | 5.00 | 25.00 | 0.50 | 6.25 | — | [Claude Opus 4.6](https://platform.claude.com/docs/en/about-claude/models/overview) |
> | `anthropic/claude-opus-4-5` | 5.00 | 25.00 | 0.50 | 6.25 | — | [Claude Opus 4.5](https://platform.claude.com/docs/en/about-claude/models/overview) |
> | `anthropic/claude-sonnet-4-6` | 3.00 | 15.00 | 0.30 | 3.75 | — | [Claude Sonnet 4.6](https://platform.claude.com/docs/en/about-claude/models/overview) |
> | `anthropic/claude-sonnet-4-5` | 3.00 | 15.00 | 0.30 | 3.75 | — | [Claude Sonnet 4.5](https://platform.claude.com/docs/en/about-claude/models/overview) |
> | `anthropic/claude-haiku-4-5` | 1.00 | 5.00 | 0.10 | 1.25 | — | [Claude Haiku 4.5](https://platform.claude.com/docs/en/about-claude/models/overview) |
>
> > [!NOTE]
> >
> > `max_output_tokens` is optional for all models, including Anthropic models. When omitted, each generation can produce up to 128,000 output tokens, capped by the model's supported limit. Set it to impose a total output-token budget across the run. An effort level or saved profile with an explicit budget still supplies that budget.
>
> Claude Fable 5.2 and Claude Opus 5.6 require non-Zero Data Retention (non-ZDR) model access. Contact [api@perplexity.ai](mailto:api@perplexity.ai) to request access.

> [tab] OpenAI
>
> > [card] OpenAI
> >
> > OpenAI GPT models.
>
> | Model | Input (\$/1M) | Output (\$/1M) | Cache read (\$/1M) | Cache write (\$/1M) | Service tiers | Docs |
> | - | - | - | - | - | - | - |
> | `openai/gpt-6.3-astra` | 8.00 (≤272k) 16.00 (>272k) | 40.00 (≤272k) 60.00 (>272k) | 95% off input | 10.00 (≤272k) 20.00 (>272k) | `fast`, `flex`, `priority` Flex requests return HTTP 400. | [OpenAI models](https://developers.openai.com/api/docs/models) |
> | `openai/gpt-6.2-sol` | 2.00 (≤272k) 4.00 (>272k) | 10.00 (≤272k) 15.00 (>272k) | 95% off input | 2.50 (≤272k) 5.00 (>272k) | `fast`, `flex`, `priority` Flex requests return HTTP 400. | [OpenAI models](https://developers.openai.com/api/docs/models) |
> | `openai/gpt-6.2-astra` | 8.00 (≤272k) 16.00 (>272k) | 40.00 (≤272k) 60.00 (>272k) | 95% off input | 10.00 (≤272k) 20.00 (>272k) | `fast`, `flex`, `priority` Flex requests return HTTP 400. | [OpenAI models](https://developers.openai.com/api/docs/models) |
> | `openai/gpt-6.1-sol` | 2.00 (≤272k) 4.00 (>272k) | 10.00 (≤272k) 15.00 (>272k) | 95% off input | 2.50 (≤272k) 5.00 (>272k) | `fast`, `flex`, `priority` | [GPT-6.1 Sol](https://developers.openai.com/api/docs/models/gpt-6.1-sol) |
> | `openai/gpt-6.1-terra` | 1.00 (≤272k) 2.00 (>272k) | 5.00 (≤272k) 7.50 (>272k) | 95% off input | 1.25 (≤272k) 2.50 (>272k) | `fast`, `flex`, `priority` | [GPT-6.1 Terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra) |
> | `openai/gpt-6-astra` | 10.00 (≤272k) 20.00 (>272k) | 50.00 (≤272k) 75.00 (>272k) | 90% off input | 12.50 (≤272k) 25.00 (>272k) | `fast`, `flex`, `priority` | [OpenAI models](https://developers.openai.com/api/docs/models) |
> | `openai/gpt-6-sol` | 2.00 (≤272k) 4.00 (>272k) | 10.00 (≤272k) 15.00 (>272k) | 90% off input | 2.50 (≤272k) 5.00 (>272k) | `fast`, `flex`, `priority` | [OpenAI models](https://developers.openai.com/api/docs/models) |
> | `openai/gpt-6-luna` | 0.10 (≤272k) 0.20 (>272k) | 0.50 (≤272k) 0.75 (>272k) | 90% off input | 0.125 (≤272k) 0.25 (>272k) | `fast`, `flex`, `priority` | [OpenAI models](https://developers.openai.com/api/docs/models) |
> | `openai/gpt-5.6-sol` | 5.00 (≤272k) 10.00 (>272k) | 30.00 (≤272k) 45.00 (>272k) | 90% off input | 6.25 (≤272k) 12.50 (>272k) | `fast`, `flex`, `priority` | [GPT-5.6](https://openai.com/index/gpt-5-6/) |
> | `openai/gpt-5.6-terra` | 2.00 (≤272k) 4.00 (>272k) | 12.00 (≤272k) 18.00 (>272k) | 90% off input | 2.50 (≤272k) 5.00 (>272k) | `fast`, `flex`, `priority` | [GPT-5.6](https://openai.com/index/gpt-5-6/) |
> | `openai/gpt-5.6-luna` | 0.20 (≤272k) 0.40 (>272k) | 1.20 (≤272k) 1.80 (>272k) | 90% off input | 0.25 (≤272k) 0.50 (>272k) | `fast`, `flex`, `priority` | [GPT-5.6](https://openai.com/index/gpt-5-6/) |
> | `openai/gpt-5.5` | 5.00 (≤272k) 10.00 (>272k) | 30.00 (≤272k) 45.00 (>272k) | 90% off input | — | `fast`, `flex`, `priority` | [GPT-5.5](https://developers.openai.com/api/docs/models/gpt-5.5) |
> | `openai/gpt-5.4` | 2.50 (≤272k) 5.00 (>272k) | 15.00 (≤272k) 22.50 (>272k) | 90% off input | — | `fast`, `flex`, `priority` | [OpenAI models](https://developers.openai.com/api/docs/models) |
> | `openai/gpt-5.4-mini` | 0.75 | 4.50 | 90% off input | — | `fast`, `flex`, `priority` | [OpenAI models](https://developers.openai.com/api/docs/models) |
> | `openai/gpt-5.4-nano` | 0.20 | 1.25 | 90% off input | — | `fast`, `flex`, `priority` Fast and Priority requests use default processing and rates. | [OpenAI models](https://developers.openai.com/api/docs/models) |
> | `openai/gpt-5.3-codex` | 3.50 | 28.00 | 90% off input | — | `fast`, `flex`, `priority` Flex requests return HTTP 400. | [OpenAI models](https://developers.openai.com/api/docs/models) |
> | `openai/gpt-5.2` | 1.75 | 14.00 | 90% off input | — | `fast`, `flex`, `priority` | [OpenAI models](https://developers.openai.com/api/docs/models) |
> | `openai/gpt-5.1` | 1.25 | 10.00 | 90% off input | — | `fast`, `flex`, `priority` | [OpenAI models](https://developers.openai.com/api/docs/models) |
>
> For GPT-6.3 Astra, GPT-6.2 Sol, and GPT-6.2 Astra, the calculator below estimates input and output costs, treating all input tokens as uncached. For tokens read from or written to the cache, use the corresponding cache rate in the table instead of the input rate.

> [tab] Google
>
> > [card] Google
> >
> > Google Gemini models.
>
> | Model | Input (\$/1M) | Output (\$/1M) | Cache read (\$/1M) | Service tiers | Docs |
> | - | - | - | - | - | - |
> | `google/gemini-4-argon` | 4.00 | 20.00 | 0.20 | — | [Gemini 4 Argon](https://ai.google.dev/gemini-api/docs/models/gemini-4-argon) |
> | `google/gemini-4-carbon` | 4.00 | 20.00 | 0.20 | — | [Gemini models](https://ai.google.dev/gemini-api/docs/models) |
> | `google/gemini-helium` | 1.50 | 7.50 | 0.075 | — | [Gemini models](https://ai.google.dev/gemini-api/docs/models) |
> | `google/gemini-4-hydrogen` | 1.50 | 7.50 | 0.075 | — | [Gemini models](https://ai.google.dev/gemini-api/docs/models) |
> | `google/gemini-4-neon` | 3.00 | 15.00 | 0.15 | — | [Gemini 4 Neon](https://aistudio.google.com/docs/models/gemini-4-neon) |
> | `google/gemini-3.8-flash` | 0.75 | 3.75 | 0.075 | — | [Gemini models](https://ai.google.dev/gemini-api/docs/models) |
> | `google/gemini-3.7-flash` | 0.75 | 3.75 | 0.075 | — | [Gemini 3.7 Flash](https://ai.google.dev/gemini-api/docs/models/gemini-3.7-flash) |
> | `google/gemini-3.6-flash` | 1.50 | 7.50 | 0.15 | — | [Gemini 3.6 Flash](https://ai.google.dev/gemini-api/docs/models/gemini-3.6-flash) |
> | `google/gemini-3.5-flash` | 1.50 | 9.00 | 0.15 | — | [Gemini models](https://ai.google.dev/gemini-api/docs/models) |
> | `google/gemini-3.5-flash-lite` | 0.30 | 2.50 | 0.03 | — | [Gemini models](https://ai.google.dev/gemini-api/docs/models) |
> | `google/gemini-3.1-pro-preview` | 2.00 (≤200k) 4.00 (>200k) | 12.00 (≤200k) 18.00 (>200k) | 0.20 (≤200k) 0.40 (>200k) | — | [Gemini models](https://ai.google.dev/gemini-api/docs/models) |
> | `google/gemini-3.1-flash-lite` | 0.25 | 1.50 | 0.025 | — | [Gemini models](https://ai.google.dev/gemini-api/docs/models) |
> | `google/gemini-3-flash-preview` | 0.50 | 3.00 | 0.05 | — | [Gemini models](https://ai.google.dev/gemini-api/docs/models) |
>
> The `google/gemini-3.8-flash` and `google/gemini-3.7-flash` rates apply through December 31, 2026. Reasoning tokens are billed at the output-token rate.

> [tab] xAI
>
> > [card] xAI
> >
> > xAI Grok models.
>
> | Model | Input (\$/1M) | Output (\$/1M) | Cache read (\$/1M) | Cache write (\$/1M) | Service tiers | Docs |
> | - | - | - | - | - | - | - |
> | `xai/grok-4.7` | 2.00 (\<200k) 4.00 (≥200k) | 6.00 (\<200k) 12.00 (≥200k) | 0.50 (\<200k) 1.00 (≥200k) | 2.00 (\<200k) 4.00 (≥200k) | — | [Grok 4.7](https://docs.x.ai/developers/models/grok-4.7) |
> | `xai/grok-4.6` | 2.00 (\<200k) 4.00 (≥200k) | 6.00 (\<200k) 12.00 (≥200k) | 0.50 (\<200k) 1.00 (≥200k) | — | — | [Grok 4.6](https://docs.x.ai/developers/models/grok-4.6) |
> | `xai/grok-4.5` | 2.00 (\<200k) 4.00 (≥200k) | 6.00 (\<200k) 12.00 (≥200k) | 0.30 (\<200k) 0.60 (≥200k) | — | — | [Grok 4.5](https://docs.x.ai/developers/models) |
> | `xai/grok-4.3` | 1.25 (\<200k) 2.50 (≥200k) | 2.50 (\<200k) 5.00 (≥200k) | 0.20 (\<200k) 0.40 (≥200k) | — | — | [Grok 4.3](https://docs.x.ai/developers/models) |
> | `xai/grok-4.20-reasoning` | 1.25 (\<200k) 2.50 (≥200k) | 2.50 (\<200k) 5.00 (≥200k) | 0.20 (\<200k) 0.40 (≥200k) | — | — | [Grok 4.20 Reasoning](https://docs.x.ai/developers/models) |
> | `xai/grok-4.20-non-reasoning` | 1.25 (\<200k) 2.50 (≥200k) | 2.50 (\<200k) 5.00 (≥200k) | 0.20 (\<200k) 0.40 (≥200k) | — | — | [Grok 4.20 Non Reasoning](https://docs.x.ai/developers/models) |

> [tab] Z.AI
>
> > [card] Z.AI
> >
> > Z.AI GLM models.
>
> | Model | Input (\$/1M) | Output (\$/1M) | Cache read (\$/1M) | Service tiers | Docs |
> | - | - | - | - | - | - |
> | `perplexity/glm-5.3` | 1.40 | 4.40 | 0.26 | — | [GLM](https://docs.z.ai) |
> | `perplexity/glm-5.3-flash` | 0.15 | 0.50 | 0.03 | — | [GLM-5.3 Flash](https://huggingface.co/zai-org/GLM-5.3-Flash) |
>
> The default limits for `perplexity/glm-5.3-flash` are 1,000,000 TPM and 5,000,000 TPH for each organization. See [Agent API Token Rate Limits](https://docs.perplexity.ai/docs/admin/rate-limits-usage-tiers.md#agent-api-token-rate-limits).

> [tab] DeepSeek
>
> > [card] DeepSeek
> >
> > DeepSeek V4 Pro, an open-weight reasoning model.
>
> | Model | Input (\$/1M) | Output (\$/1M) | Cache read (\$/1M) | Service tiers | Docs |
> | - | - | - | - | - | - |
> | `perplexity/deepseek-v4-pro-0813` | 1.32 | 3.96 | 0.044 | — | — |
>
> `perplexity/deepseek-v4-pro-0813` does not support [structured outputs](https://docs.perplexity.ai/docs/agent-api/output-control.md#structured-outputs). A request that sets `response_format` with this model fails with an `invalid_request` error. If this model is first in a `models` list, the request fails with the same error. The API does not try the next model.

> [tab] Moonshot AI
>
> > [card] Moonshot AI
> >
> > Kimi K3 — Moonshot AI's flagship reasoning model.
>
> | Model | Input (\$/1M) | Output (\$/1M) | Cache read (\$/1M) | Service tiers | Docs |
> | - | - | - | - | - | - |
> | `perplexity/kimi-k3` | 3.00 | 15.00 | 0.30 | — | [Kimi K3](https://huggingface.co/moonshotai/Kimi-K3) |
>
> > [!NOTE]
> >
> > Kimi K3 accepts `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, and `max` reasoning effort. `minimal` uses low effort, while `xhigh` and `max` use maximum effort. Reasoning tokens are billed at the output-token rate.

> [tab] NVIDIA
>
> > [card] NVIDIA
> >
> > Nemotron 3.5 Super is a reasoning model with a 1,048,576-token context window and up to 131,072 output tokens. It accepts text input only.
>
> | Model | Input (\$/1M) | Output (\$/1M) | Cache read (\$/1M) | Service tiers | Docs |
> | - | - | - | - | - | - |
> | `perplexity/nemotron-3.5-super-120b-a12b` | 0.20 | 0.50 | 0.04 | — | — |

> [tab] Perplexity
>
> > [card] Perplexity
> >
> > Perplexity Hydra 1 Flash has a 1,048,576-token context window and returns up to 32,768 output tokens. To let Sonar search the web, add the [`web_search`](https://docs.perplexity.ai/docs/agent-api/tools/web-search) tool.
>
> | Model | Input (\$/1M) | Output (\$/1M) | Cache read (\$/1M) | Service tiers | Docs |
> | - | - | - | - | - | - |
> | `perplexity/hydra-1-flash` | 0.15 | 0.50 | 0.03 | — | — |
> | `perplexity/sonar` | 0.25 | 2.50 | 0.0625 | — | — |
>
> For [structured outputs](https://docs.perplexity.ai/docs/agent-api/output-control.md#structured-outputs) with `perplexity/hydra-1-flash`, ask for a JSON object and list every schema key in your prompt. In our tests, a prompt that did not list the schema keys returned HTTP 500 with the message `upstream structured output failed`.

## Service tiers

Omit `service_tier`, or set it to `auto` or `default`, to use default processing. To calculate token costs, check `service_tier` in the response. Use the listed token prices for `default`, multiply them by 0.5 for `flex`, or multiply them by 2 for `priority`. The API accepts `fast` as an alias for `priority`.

With default processing, the response's `service_tier` is `default`, `standard`, or `auto`. The listed token prices apply to all three values. The value depends on the model, and it can be different for two responses from the same model. An `incomplete` response can report `default` for a model that reports `standard` or `auto` when the response is `completed`. `standard` is a response value only. A request that sets `service_tier` to `standard` returns HTTP 400 with the message `validation failed: service tier must be one of: auto default flex priority`.

When you provide `model` or `models`, the Agent API applies `flex` or `priority` only if the selected model or every model in a fallback list supports that tier. Requests that specify only an effort level or profile retain the tier until the model is resolved. A tier in the **Service tiers** column does not guarantee that the API will serve the request on that tier. As the examples below show, the API can use default processing or reject the request.

`openai/gpt-6.3-astra`, `openai/gpt-6.2-sol`, `openai/gpt-6.2-astra`, and `openai/gpt-5.3-codex` list `flex`, but a request that sets `model` to one of them and `service_tier` to `flex` returns HTTP 400 with the message `invalid request`. For these four models, omit `service_tier` or set it to `auto`, `default`, or `priority`.

`openai/gpt-5.4-nano` lists `fast` and `priority`, but a request that sets `model` to `openai/gpt-5.4-nano` and `service_tier` to `fast` or `priority` uses default processing and bills at the listed token prices. The response shows `"service_tier": "default"`.

> [!WARNING]
>
> Not all third-party models support all features (e.g., reasoning, tools). Check model documentation for specific capabilities.

## Reasoning effort

Set `reasoning.effort` to `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, or `max`. This field controls the reasoning of the model that you select. It is separate from the [`effort`](https://docs.perplexity.ai/docs/agent-api/effort) parameter.

Some models do not accept every value. A request with a value that the model does not accept returns HTTP 400 with the message `invalid request`.

| Model | Values that return HTTP 400 |
| - | - |
| `openai/gpt-5.1` | `xhigh`, `max` |
| `perplexity/deepseek-v4-pro-0813` | All seven values |
| `xai/grok-4.20-reasoning` | All seven values |

For a model that rejects all seven values, omit `reasoning`.

## Using a Model

```python Python theme={null}
from perplexity import Perplexity

client = Perplexity()

response = client.responses.create(
    model="openai/gpt-6.2-sol",
    input="Explain the difference between supervised and unsupervised learning in machine learning.",
    max_output_tokens=300,
)

print(f"Response ID: {response.id}")
print(response.output_text)
```

```typescript Typescript theme={null}
import Perplexity from '@perplexity-ai/perplexity_ai';

const client = new Perplexity();

const response = await client.responses.create({
    model: "openai/gpt-6.2-sol",
    input: "Explain the difference between supervised and unsupervised learning in machine learning.",
    max_output_tokens: 300,
});

console.log(`Response ID: ${response.id}`);
console.log(response.output_text);
```

```bash cURL theme={null}
curl https://api.perplexity.ai/v1/agent \
  -H "Authorization: Bearer $PERPLEXITY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "openai/gpt-6.2-sol",
    "input": "Explain the difference between supervised and unsupervised learning in machine learning.",
    "max_output_tokens": 300
  }' | jq
```

> [accordion] Response
>
> ```json theme={null}
> {
>   "id": "resp_85783af3-39c4-4565-9f09-144482151abf",
>   "created_at": 1779391438,
>   "model": "openai/gpt-6.2-sol",
>   "object": "response",
>   "output": [
>     {
>       "results": [
>         {
>           "id": 1,
>           "snippet": "Supervised learning is a machine learning technique that uses labeled data sets to train artificial intelligence (AI) models to identify the underlying patterns and relationships.\nThe goal of the...",
>           "title": "What Is Supervised Learning? | IBM",
>           "url": "https://www.ibm.com/think/topics/supervised-learning",
>           "date": "2025-09-12",
>           "last_updated": "2026-03-31",
>           "source": "web"
>         },
>         {
>           "id": 2,
>           "snippet": "Unsupervised learning, also known as unsupervised machine learning, uses machine learning (ML) algorithms to analyze and cluster unlabeled data sets.\nThese algorithms discover hidden patterns or data...",
>           "title": "What Is Unsupervised Learning? - IBM",
>           "url": "https://www.ibm.com/think/topics/unsupervised-learning",
>           "date": "2021-09-23",
>           "last_updated": "2026-03-31",
>           "source": "web"
>         },
>         {
>           "id": 3,
>           "snippet": "The difference between supervised and unsupervised **learning lies in how they use data and their goals**.\n**Supervised learning** relies on **labeled datasets, where each input is paired with a...",
>           "title": "Difference between Supervised and Unsupervised Learning",
>           "url": "https://www.geeksforgeeks.org/machine-learning/difference-between-supervised-and-unsupervised-learning/",
>           "date": "2025-07-11",
>           "last_updated": "2026-05-19",
>           "source": "web"
>         },
>         {
>           "id": 4,
>           "snippet": "Supervised learning is a type of machine learning where a model learns from labelled data, meaning each input has a correct output.\nThe model compares its predictions with actual results and improves...",
>           "title": "Supervised Machine Learning - GeeksforGeeks",
>           "url": "https://www.geeksforgeeks.org/machine-learning/supervised-machine-learning/",
>           "date": "2026-05-09",
>           "last_updated": "2026-05-19",
>           "source": "web"
>         },
>         {
>           "id": 5,
>           "snippet": "Unsupervised Learning is a type of machine learning where the model works without labelled data.\nIt learns patterns on its own by grouping similar data points or finding hidden structures without any...",
>           "title": "Unsupervised Machine Learning - GeeksforGeeks",
>           "url": "https://www.geeksforgeeks.org/machine-learning/unsupervised-learning/",
>           "date": "2026-04-30",
>           "last_updated": "2026-05-19",
>           "source": "web"
>         },
>         {
>           "id": 6,
>           "snippet": "The biggest difference between supervised and unsupervised machine learning is the type of data used.\nSupervised learning uses labeled training data, and unsupervised learning does not.\nMore simply...",
>           "title": "Supervised vs. unsupervised learning - Google Cloud",
>           "url": "https://cloud.google.com/discover/supervised-vs-unsupervised-learning",
>           "date": null,
>           "last_updated": "2026-05-18",
>           "source": "web"
>         },
>         {
>           "id": 7,
>           "snippet": "Supervised learning is a category of machine learning that uses labeled datasets to train algorithms to predict outcomes and recognize patterns.\nUnlike unsupervised learning, supervised learning...",
>           "title": "What is Supervised Learning? | Google Cloud",
>           "url": "https://cloud.google.com/discover/what-is-supervised-learning",
>           "date": "2025-04-12",
>           "last_updated": "2026-05-18",
>           "source": "web"
>         },
>         {
>           "id": 8,
>           "snippet": "Unsupervised learning in artificial intelligence is a type of machine learning that learns from data without human supervision.\nUnlike supervised learning, unsupervised machine learning models are...",
>           "title": "What is unsupervised learning? - Google Cloud",
>           "url": "https://cloud.google.com/discover/what-is-unsupervised-learning",
>           "date": null,
>           "last_updated": "2026-05-19",
>           "source": "web"
>         },
>         {
>           "id": 9,
>           "snippet": "- Supervised vs. unsupervised learning serve different purposes: supervised learning uses labeled data to make precise predictions and classifications, while unsupervised learning finds hidden...",
>           "title": "Supervised vs Unsupervised Learning - Databricks",
>           "url": "https://www.databricks.com/blog/supervised-vs-unsupervised-learning",
>           "date": "2026-02-17",
>           "last_updated": "2026-05-20",
>           "source": "web"
>         },
>         {
>           "id": 10,
>           "snippet": "Supervised learning algorithms train on sample data that specifies both the algorithm's input and output.\nFor example, the data could be images of handwritten numbers that are annotated to indicate...",
>           "title": "Supervised vs Unsupervised Learning - Difference Between ... - AWS",
>           "url": "https://aws.amazon.com/compare/the-difference-between-machine-learning-supervised-and-unsupervised/",
>           "date": "2026-05-13",
>           "last_updated": "2026-05-20",
>           "source": "web"
>         },
>         {
>           "id": 11,
>           "snippet": "In a supervised learning model, the algorithm learns on a labeled dataset, providing an answer key that the algorithm can use to evaluate its accuracy on training data.\n...\nIf you’re learning a task...",
>           "title": "NVIDIA Blog: Supervised Vs. Unsupervised Learning",
>           "url": "https://blogs.nvidia.com/blog/supervised-unsupervised-learning/",
>           "date": "2018-08-02",
>           "last_updated": "2026-04-13",
>           "source": "web"
>         },
>         {
>           "id": 12,
>           "snippet": "**Supervised Learning** is a machine learning approach where models are trained on labeled data—input examples paired with correct output answers.\nThe algorithm learns to map inputs to outputs by...",
>           "title": "What is Supervised Learning? - Stanford HAI",
>           "url": "https://hai.stanford.edu/ai-definitions/what-is-supervised-learning",
>           "date": "2024-09-10",
>           "last_updated": "2026-05-06",
>           "source": "web"
>         },
>         {
>           "id": 13,
>           "snippet": "**Unsupervised learning** is a framework in machine learning where, in contrast to supervised learning, algorithms learn patterns exclusively from unlabeled data.",
>           "title": "Unsupervised learning - Wikipedia",
>           "url": "https://en.wikipedia.org/wiki/Unsupervised_learning",
>           "date": "2003-05-25",
>           "last_updated": "2026-03-31",
>           "source": "web"
>         },
>         {
>           "id": 14,
>           "snippet": "The difference between supervised and unsupervised learning is simple: it's about how much human guidance you give the machine learning algorithm.\n...\nIn supervised learning, humans provide more...",
>           "title": "Supervised vs. Unsupervised Learning: The Basics Explained | TDWI",
>           "url": "https://tdwi.org/blogs/ai-101/2025/09/supervised-vs-unsupervised-learning.aspx",
>           "date": "2025-09-20",
>           "last_updated": "2026-05-21",
>           "source": "web"
>         }
>       ],
>       "type": "search_results",
>       "queries": [
>         "supervised learning definition",
>         "unsupervised learning definition",
>         "difference between supervised and unsupervised learning"
>       ]
>     },
>     {
>       "id": "msg_edef631a-cd00-4ba7-85ab-cea139ca9f13",
>       "content": [
>         {
>           "text": "Supervised learning learns from **labeled** examples to predict known outcomes, while unsupervised learning finds structure in **unlabeled** data without predefined outputs.[web:1][web:2][web:6][web:8]\n\n## Core idea\n\n- Supervised learning uses datasets where each input (features) comes with a correct output label, and the model learns a mapping from inputs to outputs to make predictions on new data.[web:1][web:7][web:12]  \n- Unsupervised learning uses datasets that have inputs only, with no labels, and algorithms try to discover patterns such as clusters, groups, or anomalies in the data.[web:2][web:5][web:8][web:13]\n\n## Data and “answers”\n\n- In supervised learning, training data is “labeled,” meaning each example is paired with the right answer (for example, an email plus a tag “spam” or “not spam”).[web:1][web:4][web:7][web:10][web:12]  \n- In unsupervised learning, the data is “unlabeled”; the model receives raw examples and must organize them or detect structure without being told the correct answer for each case.[web:2][web:5][web:8][web:13]\n\n## Typical goals\n\n- Supervised learning aims at prediction: classification (discrete labels like spam/not spam) and regression (continuous values like house prices), with a clear, predefined target variable.[web:1][web:3][web:9]  \n- Unsupervised learning aims at pattern discovery: clustering similar items, finding hidden groupings, dimensionality reduction, or detecting outliers without a predefined target.[web:2][web:3][web:5][web:8][web:9]\n\n## Examples of each\n\n- Common supervised methods and tasks include logistic regression for spam detection, decision trees for credit approval, and image classifiers trained on labeled pictures of objects.[web:1][web:4][web:7][web:9][web:10]  \n- Common unsupervised methods and tasks include k-means clustering for grouping customers by behavior, anomaly detection in network traffic, and algorithms like PCA for compressing or visualizing high-dimensional data.[web:2][web:3][web:5][web:8][web:9]\n\n## Practical trade‑offs\n\n- Supervised learning typically delivers more accurate, measurable predictions but requires substantial human effort to create labeled datasets and a clear definition of the prediction goal.[web:2][web:6][web:7][web:9][web:14]  \n- Unsupervised learning requires less upfront labeling work and is well suited for exploration and discovering unknown structure, but its results are often harder to evaluate because there is no single “correct” answer.[web:2][web:3][web:8][web:9][web:14]",
>           "type": "output_text",
>           "annotations": [],
>           "logprobs": []
>         }
>       ],
>       "role": "assistant",
>       "status": "completed",
>       "type": "message"
>     }
>   ],
>   "status": "completed",
>   "error": null,
>   "usage": {
>     "input_tokens": 6599,
>     "output_tokens": 657,
>     "total_tokens": 7256,
>     "cost": {
>       "currency": "USD",
>       "input_cost": 0.01206,
>       "output_cost": 0.01314,
>       "total_cost": 0.02913,
>       "cache_creation_cost": null,
>       "cache_read_cost": 0.00143,
>       "tool_calls_cost": 0.0025
>     },
>     "input_tokens_details": {
>       "cache_creation_input_tokens": 0,
>       "cache_read_input_tokens": 3584,
>       "cached_tokens": 3584
>     },
>     "tool_calls_details": {
>       "search_web": {
>         "invocation": 1
>       }
>     },
>     "output_tokens_details": {
>       "reasoning_tokens": 0
>     }
>   },
>   "completed_at": 1779391438
> }
> ```

> [!TIP]
>
> **See Your Costs in Real-Time:** Every response includes a `usage` field with exact input tokens, output tokens, and cache read tokens. Calculate your cost instantly using the pricing table above.
>
> ```json theme={null}
> {
>   "usage": {
>     "input_tokens": 150,
>     "output_tokens": 320,
>     "total_tokens": 470
>   }
> }
> ```

## Model Fallback

For high-availability applications, you can specify multiple models in a fallback chain. When one model fails or is unavailable, the API automatically tries the next model in the chain.

> [card] [Model Fallback Chain](https://docs.perplexity.ai/docs/agent-api/model-fallback.md)
>
> Learn how to use model fallback chains to ensure high availability and reliability by automatically trying multiple models when one fails.

> [!NOTE]
>
> **Example:**
>
> ```python theme={null}
> response = client.responses.create(
>     models=["openai/gpt-6.2-sol", "anthropic/claude-sonnet-5-5", "google/gemini-4-hydrogen"],
>     input="Your question here",
>     max_output_tokens=8192,
> )
> ```
>
> For detailed examples, pricing information, and best practices, see the [Model Fallback documentation](https://docs.perplexity.ai/docs/agent-api/model-fallback.md).

## Next Steps

> [card] [Web Search](https://docs.perplexity.ai/docs/agent-api/tools/web-search.md)
>
> Equip your model with web search for source-grounded context.

> [card] [Prompt Guide](https://docs.perplexity.ai/docs/agent-api/prompt-guide.md)
>
> Write prompts that get the most out of the Agent API.

> [card] [Output Control](https://docs.perplexity.ai/docs/agent-api/output-control.md)
>
> Shape responses with structured outputs and JSON schemas.

> [card] [Finance Search](https://docs.perplexity.ai/docs/agent-api/tools/finance-search.md)
>
> Query market data, filings, and ticker-level information.
