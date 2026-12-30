# TokenTokenToken (Token³)

Stylized as **Token³** (Token cubed), inspired by CamelCamelCamel.

**Same model. Different price.** A transparent, static LLM inference-pricing dashboard with **reviewed comparisons** and a broader **source-native catalog explorer**. The [original MVP plan](docs/mvp-plan.md) is historical context; the scope below and the linked implementation guides describe the expanded project.

React + TypeScript + Vite render versioned data; Python observes official provider APIs and pricing documents. There is no backend, SQL database, paid storage, inference routing, BYOK, or benchmark/inference traffic from the dashboard or collectors. Optional collector-only API keys enable additional structured sources; visitors need no keys.

### Current scope and operating mode

- **Compare:** reviewed model/offer identities only, with separate USD/EUR/DBU/AI Credit views, cross-basis quote pills, workload presets and estimates, visual relative-cost bars, tier/region/prompt-band constraints, visible workload-fit uncertainty, provenance, and explicitly reviewed exports. A grouped reviewed-price digest highlights actual quote updates; an expandable model × billing-source workload price map preserves tier, region, variant, freshness and fit uncertainty. Single-date histories use a first-observation snapshot; multi-date histories use real observed-price charts. Search the model picker or use a six-item recent-model list instead of a full-catalog watchlist.
- **Models and Providers:** grouped by pipeline layer (`Reviewed Layer`, `Source Warehouse`, `Pipeline & Audit`), separating reviewed and provider-scoped directories with creator/family/provider/weight-access/provider-depth or modality/billing/pricing-state/review-link filters. Provider detail pages show a provider's curated reviewed comparison offerings in context alongside its lazy-loaded source-native catalog. Lightweight indexes lead to on-demand native evidence, including unknown prices, currencies and non-token units. Discovery never makes a record calculator-eligible.
- **Changes:** reviewed changes and separate native amount, billing-rule and catalog timelines. Native history opens as observation batches; event pages load bounded chunks. Explicit full-history searches examine all matching batches, never just the visible page. These are not mixed-unit price charts or launch/delisting announcements.
- **Historical evidence:** search recovered model IDs, SKUs, document rows and PDF pages across 47 explicitly selected groups. Inspect source captures, original expressions, provenance, distinct dates and partial-coverage checks; export the complete filtered historical selection separately. Historical research also accepts [best-effort attributed reports and archive decoding](docs/historical-corroboration.md) from news, public social sources, embedded regional price attributes and conservative PDF tables. These derivative reports retain uncertainty and conflicts in separate research files; the current app does not ingest them or promote them into comparisons. See the [complete selected-target recovery audit](docs/historical-target-recovery.md) for recovered targets and remaining public-access limits.
- **Coverage:** distinct reviewed-model/active-offer, source-listing and native-record counts, billing/pricing facets, comparison-depth limits and per-source check status. No misleading percentage combines those different denominators.
- **Operations:** daily collection and CI are active; main-branch CI/collection failures create no-AI issue handoffs for a manually launched local coding agent.
- **Publishing:** `main` releases remain pinned to the dispatch SHA and gated by `ENABLE_PAGES=true`. Per the December 30, 2026 standing release authorization, dispatching `deploy.yml` on `main` after merging changes no longer requires separate per-release manual authorization; automatic post-collection updates (`ENABLE_COLLECTION_PUBLISH=true`) remain strictly data-only relative to the last successful Pages code baseline and require successful strict collection, the exact pushed snapshot and full checks. A push alone never deploys. See [publishing and activation](docs/publishing.md).
- **Not enabled:** the legacy paid-API self-healing workflow. A subscription worker was considered and deferred; no worker or hosted AI repair/review has been configured.

Collector health, retained reviewed coverage, native pricing certainty and freshness are independent. Missing prices are not free; a successful recent collection does not mean all records were reviewed. See [the three data layers and dashboard views](docs/dashboard-data-organization.md).

OpenRouter's exact public model list establishes gateway listing availability only after validating its total, final-page marker and unique public IDs. Missing reviewed offers become inactive while their identities, last-good prices and history remain retained; this does not establish upstream model retirement. Incomplete catalogs and unsupported quote conditions still fail collection. See [OpenRouter availability checks](docs/pricing-sources.md#openrouter-public-catalog-availability).

For development and coding-agent work, start with [AGENTS.md](AGENTS.md). [Documentation maintenance](#documentation-and-maintenance) is part of completing a change.

## Run locally

Requires Node.js 22.12+ (Node 24 recommended), Python 3.9+ (3.12 recommended), and npm.

```bash
python3 -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
npm ci
npm run dev
```

Open **http://localhost:5173**. Native chunk verification uses Web Crypto: use localhost or HTTPS, not an insecure LAN HTTP origin. Real observations and historical evidence are included; no collection is required. Local development/builds verify the historical ledger with Python; requirements also pin PDF extraction and the free Brotli codec used by archive research. Before `npm run dev`, create/activate `.venv` and install `requirements.txt` using the commands below. Visitors to the published static site need no Python or credentials.

To refresh official prices:

```bash
python3 -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m scripts.collect --strict
```

`npm run collect` uses `python3` from your current environment. The retained directory spans 47 provider groups; 46 collectors are enabled after the explicit Castform stop. Complete pagination, large documents and network retries can take several minutes. The dashboard’s Refresh button reloads the **published files**, not live provider sources.

### API-first collection

DeepInfra, Novita, Azure and AWS use structured APIs/price feeds without keys. Fireworks prefers its pricing/catalog API when `FIREWORKS_API_KEY` is set. **Together comparisons are paused**: free document inventory continues, but retained Together quotes cannot enter current calculators, rankings, price-map cells or comparison CSVs. The deposit-gated API is not contacted, even if a local `TOGETHER_API_KEY` exists. No deposit or API spending is authorized. Its API adapter is retained for a separately reviewed future resumption. Vertex adds a complete public USD Cloud Billing SKU catalog when `GOOGLE_CLOUD_BILLING_API_KEY` is set; its reviewed dashboard quotes use the official Gemini pricing page and separate Partner Models Pricing page for Claude until SKU-to-offering mapping is curated. Enable the Cloud Billing API and restrict that key to it. This does not access negotiated billing-account prices.

```bash
cp .env.example .env
# Edit .env locally with optional credentials; it is gitignored.
set -a
source .env
set +a
python -m scripts.collect --strict
```

Python does **not** load `.env` automatically. Set `FIREWORKS_API_KEY` and `GOOGLE_CLOUD_BILLING_API_KEY` as GitHub repository Actions secrets for their optional hosted sources. Together's API is paused and its key is not passed to collection. `collect.yml` passes them to collection and, on failure, the trusted context-preparation step for exact-value redaction. They are never passed to the issue reporter, frontend, or AI jobs. The separate manual `inspect-fireworks.yml` diagnostic can receive `FIREWORKS_API_KEY` to inspect catalog structure without saving response bodies. Never use `VITE_` variables for secrets: those are bundled into the public app.

For the active optional Fireworks/Vertex API paths, if a key is missing or an API request fails, collection uses the official document and records the reason in `status.json` and `provider_inventory.json` (`source_kind`, `fallback_reason`), as well as the CLI output. A successfully fetched API response with incompatible curated pricing is never silently replaced with guessed prices. Its last good curated prices remain; independently valid full-inventory records can still be retained. Ordinary collection's new public raw responses are transient diagnostics, not permanent Git snapshots. The separately authorized historical ledger retains selected public historical evidence as described below. API requests use headers, never keys in archived URLs; authenticated redirects are rejected. No inference endpoint is called.

OpenAI, Anthropic, Gemini Developer API and Groq's documented model-list responses do not expose list-price fields. Their official pricing documents remain necessary; model availability APIs and account usage/cost APIs are not substitutes for public price catalogs. See [the source/API capability review](docs/pricing-sources.md).

## What’s built

- Searchable model selector and recent-model navigation for 169 manually curated canonical models, including recent OpenAI/Claude releases and broader Google, Qwen, DeepSeek, GLM, MiniMax, Kimi, Nemotron, Llama and Grok coverage.
- Current input/output/cache read/cache write comparisons with precision, context, variant, service tier, and region.
- Per-request, total-workload, and per-million-request cost calculations. Set requests to `1,000,000` for that total.
- Cheapest estimate for your actual input/output/cache mix; inapplicable prompt-price bands and known context/output limits cannot win.
- Standard/priority/flex/all-tier filters, separate USD/EUR/DBU/AI Credit comparison bases, explicit DeepSeek peak/off-peak scenarios, sortable prices and estimates, expandable provenance, and correctly labeled comparison CSV export.
- Input/output/cache-read history with stepped lines, date ranges, provider toggles, and an exact-observations table.
- Separate reviewed-price, native-amount, billing-rule, and catalog change feeds; source absence never implies discontinuation.
- Provider-native exploration across all 47 groups: search/filter, original billing rules/units, source scope, provenance, record details, lazy history, and filtered JSON exports.
- A broader provider-scoped API model/route/flavor directory, separate from reviewed canonical models. Collected listing counts are not unique-model counts.
- Collector health, calculation methodology, reviewed dataset downloads, and independent pricing/review/freshness labels.
- Responsive layout, dark theme, keyboard controls, and shareable URLs containing model, tier, view, workload, provider, native record, directory, and feed.
- Readable typography inspired by OpenRouter’s benchmarks page: 16px body text, 14px secondary text/controls, 12px metadata, and 20px section headings. Mobile layouts reflow instead of shrinking text.
- A pricing-workbench design with a shared paper canvas, compact model/billing-basis strip, unboxed quote summaries, an emphasized workload total, and coordinated light/dark themes. The [saved design system](.interface-design/system.md) records the approved patterns for future UI work.
- Daily collection, no-AI failure tickets, automated unit/collector/browser/documentation checks, and a separately gated manual Pages deployment workflow.

### Reviewed coverage and collection scope

Reviewed baseline: **169 canonical models / 449 recorded offerings / 34 reviewed providers** (2026-11-14).

These are identities retained in the checked-in reviewed dataset, **including inactive offerings**, not a promise of 449 currently available or healthy comparisons. The November 14 collection observed two additional Vercel MiniMax M3 Standard prompt-band identities while retaining the original unbanded identity and history; model and provider counts are unchanged. The dashboard and `data/offerings.json` / `data/status.json` show current active coverage and health. The model/provider table below includes retained historical reviewed relationships; a no-longer-listed offering is not proof of vendor discontinuation. Together's recorded relationships remain in the baseline, but current comparisons are explicitly paused by `config/provider_policies.json`; free document inventory continues.

Retained base quotes with unreviewed required billing conditions are marked explicitly and excluded from estimates, cheapest-price results and comparable chart series. Comparison CSVs include `pricing_scope_verified`; unverified rows have blank estimates. Original base observations remain available without assigning a historical peak/off-peak period.

This is the complete **reviewed canonical model list**, not every model name, route, flavor or SKU in the broader native inventory. Canonical IDs keep versions and variants explicit.

| Canonical model | Canonical ID | Providers with recorded reviewed offerings (including inactive) |
| --- | --- | --- |
| GPT-OSS 120B | `openai/gpt-oss-120b` | Amazon Bedrock, Cerebras, Cloudflare Workers AI, Databricks, DeepInfra, Fireworks, Groq, Hugging Face Inference, Nebius Token Factory, Novita, OVHcloud AI Endpoints, OpenRouter, Oracle Cloud Generative AI, Scaleway Generative APIs, Together AI |
| GPT-OSS 20B | `openai/gpt-oss-20b` | Amazon Bedrock, Cloudflare Workers AI, Databricks, DeepInfra, Groq, Novita, OVHcloud AI Endpoints, OpenRouter, Oracle Cloud Generative AI |
| Llama 3.3 70B Instruct | `meta/llama-3.3-70b-instruct` | Cloudflare Workers AI, Databricks, DeepInfra, Novita, OpenRouter, Together AI |
| Llama 3.1 8B Instruct | `meta/llama-3.1-8b-instruct` | Cloudflare Workers AI, Databricks, DeepInfra, Novita |
| Qwen3 235B A22B Instruct 2507 | `qwen/qwen3-235b-a22b-instruct-2507` | DeepInfra, Novita |
| GPT-5.4 (2026-03-05) | `openai/gpt-5.4` | Castform, Microsoft Foundry (Azure OpenAI), OpenAI API |
| GPT-5.4 mini (2026-03-17) | `openai/gpt-5.4-mini` | Castform, Microsoft Foundry (Azure OpenAI), OpenAI API |
| Claude Sonnet 4.6 | `anthropic/claude-sonnet-4.6` | Amazon Bedrock, Anthropic API, Google Vertex AI |
| Claude Opus 4.6 | `anthropic/claude-opus-4.6` | Amazon Bedrock, Anthropic API, Google Vertex AI |
| Claude Haiku 4.5 (2025-10-01) | `anthropic/claude-haiku-4.5` | Amazon Bedrock, Anthropic API, Google Vertex AI |
| Gemini 3.8 Flash | `google/gemini-3.8-flash` | Google Gemini API, Google Vertex AI |
| Gemini 3.5 Flash-Lite | `google/gemini-3.5-flash-lite` | Google Gemini API, Google Vertex AI |
| GPT-6 Astra | `openai/gpt-6-astra` | OpenAI API, Vercel AI Gateway |
| GPT-6.1 Sol | `openai/gpt-6.1-sol` | OpenAI API, Vercel AI Gateway |
| GPT-6 Luna | `openai/gpt-6-luna` | OpenAI API, Vercel AI Gateway |
| GPT-6 Sol | `openai/gpt-6-sol` | OpenAI API, Vercel AI Gateway |
| Claude Opus 5.5 | `anthropic/claude-opus-5.5` | Anthropic API, DeepInfra, Snowflake Cortex, Vercel AI Gateway |
| Claude Sonnet 5.5 | `anthropic/claude-sonnet-5.5` | Anthropic API, DeepInfra, Vercel AI Gateway |
| Claude Haiku 5.5 | `anthropic/claude-haiku-5.5` | Anthropic API, Vercel AI Gateway |
| Claude Fable 5 | `anthropic/claude-fable-5` | Anthropic API, DeepInfra, Vercel AI Gateway |
| Claude Fable 5.1 | `anthropic/claude-fable-5.1` | Anthropic API, Vercel AI Gateway |
| Claude Mythos 5.1 | `anthropic/claude-mythos-5.1` | Anthropic API |
| Gemini 3.1 Pro Preview | `google/gemini-3.1-pro-preview` | Google Gemini API, Vercel AI Gateway |
| Gemma 4 31B IT | `google/gemma-4-31b-it` | DeepInfra, Novita, Vercel AI Gateway |
| Gemma 4 26B A4B IT | `google/gemma-4-26b-a4b-it` | Castform, DeepInfra, Novita, Vercel AI Gateway |
| Gemma 4 E4B IT | `google/gemma-4-e4b-it` | DeepInfra |
| Qwen3.8 27B | `qwen/qwen3.8-27b` | Alibaba Cloud Model Studio, Cerebras, Cloudflare Workers AI, DeepInfra, Groq, Hugging Face Inference, Nebius Token Factory, Novita, Vercel AI Gateway |
| Qwen3.8 2.4T A95B | `qwen/qwen3.8-2.4t-a95b` | DeepInfra, Novita, Vercel AI Gateway |
| Qwen3.8 Flash | `qwen/qwen3.8-flash` | Alibaba Cloud Model Studio, DeepInfra, Novita, Vercel AI Gateway |
| Qwen3.8 Max | `qwen/qwen3.8-max` | Alibaba Cloud Model Studio, DeepInfra, Novita, Vercel AI Gateway |
| DeepSeek V4.1 Flash | `deepseek/deepseek-v4.1-flash` | DeepInfra, DeepSeek, Novita, Vercel AI Gateway |
| DeepSeek V4 Pro 0813 | `deepseek/deepseek-v4-pro-0813` | Arcee AI, DeepInfra, DeepSeek, Hugging Face Inference, Nebius Token Factory, Novita, Perplexity API, Vercel AI Gateway |
| GLM-5.3 | `zai/glm-5.3` | Alibaba Cloud Model Studio, Arcee AI, Cloudflare Workers AI, DeepInfra, Hugging Face Inference, Nebius Token Factory, Novita, Perplexity API, Snowflake Cortex, Vercel AI Gateway, Z.ai |
| GLM-5.3 Flash | `zai/glm-5.3-flash` | Arcee AI, Cloudflare Workers AI, DeepInfra, Hugging Face Inference, Nebius Token Factory, Novita, Perplexity API, Vercel AI Gateway, Z.ai |
| GLM-5.3 FlashX | `zai/glm-5.3-flashx` | Vercel AI Gateway, Z.ai |
| MiniMax M3 | `minimax/minimax-m3` | DeepInfra, MiniMax, Vercel AI Gateway |
| Kimi K3 | `moonshotai/kimi-k3` | Arcee AI, DeepInfra, Moonshot AI, Novita, Perplexity API, Snowflake Cortex, Vercel AI Gateway |
| Kimi K2.7 Code | `moonshotai/kimi-k2.7-code` | DeepInfra, Moonshot AI, Novita, Vercel AI Gateway |
| Nemotron 3.5 Lightning | `nvidia/nemotron-3.5-lightning` | DeepInfra, Vercel AI Gateway |
| Nemotron 3 Ultra 550B A55B | `nvidia/nemotron-3-ultra-550b-a55b` | DeepInfra, Vercel AI Gateway |
| Nemotron 3 Super 120B A12B | `nvidia/nemotron-3-super-120b-a12b` | DeepInfra, Vercel AI Gateway |
| Nemotron 3 Nano 30B A3B | `nvidia/nemotron-3-nano-30b-a3b` | DeepInfra, Novita, Vercel AI Gateway |
| Llama 4 Maverick 17B 128E Instruct | `meta/llama-4-maverick-17b-128e-instruct` | DeepInfra, Novita, Vercel AI Gateway |
| Llama 4 Scout 17B 16E Instruct | `meta/llama-4-scout-17b-16e-instruct` | DeepInfra, Novita, Vercel AI Gateway |
| Grok 4.7 | `xai/grok-4.7` | Vercel AI Gateway, xAI |
| GPT-6.1 Terra | `openai/gpt-6.1-terra` | OpenAI API |
| GPT-5.6 Sol | `openai/gpt-5.6-sol` | Castform, OpenAI API |
| GPT-5.6 Terra | `openai/gpt-5.6-terra` | Castform, OpenAI API |
| GPT-5.6 Luna | `openai/gpt-5.6-luna` | Castform, OpenAI API |
| GPT-5.5 | `openai/gpt-5.5` | OpenAI API |
| GPT-5.5 Pro | `openai/gpt-5.5-pro` | OpenAI API |
| GPT-5.4 Pro | `openai/gpt-5.4-pro` | OpenAI API |
| GPT-5.4 nano | `openai/gpt-5.4-nano` | Castform, OpenAI API |
| GPT-5.2 | `openai/gpt-5.2` | OpenAI API |
| GPT-5.2 Pro | `openai/gpt-5.2-pro` | OpenAI API |
| GPT-5.1 | `openai/gpt-5.1` | OpenAI API |
| GPT-5 | `openai/gpt-5` | OpenAI API |
| GPT-5 mini | `openai/gpt-5-mini` | OpenAI API |
| GPT-5 nano | `openai/gpt-5-nano` | OpenAI API |
| GPT-5 Pro | `openai/gpt-5-pro` | OpenAI API |
| GPT-4.1 | `openai/gpt-4.1` | OpenAI API |
| GPT-4.1 mini | `openai/gpt-4.1-mini` | OpenAI API |
| GPT-4O | `openai/gpt-4o` | OpenAI API |
| GPT-4O mini | `openai/gpt-4o-mini` | OpenAI API |
| o3-pro | `openai/o3-pro` | OpenAI API |
| o3 | `openai/o3` | OpenAI API |
| Claude Sonnet 4.5 | `anthropic/claude-sonnet-4.5` | Anthropic API |
| Claude Opus 4.5 | `anthropic/claude-opus-4.5` | Anthropic API |
| Claude Opus 4.7 | `anthropic/claude-opus-4.7` | Anthropic API |
| Claude Opus 4.8 | `anthropic/claude-opus-4.8` | Anthropic API |
| Claude Sonnet 5 | `anthropic/claude-sonnet-5` | Anthropic API |
| Claude Opus 5 | `anthropic/claude-opus-5` | Anthropic API |
| Claude Mythos 5 | `anthropic/claude-mythos-5` | Anthropic API |
| Gemini 4 Argon | `google/gemini-4-argon` | Google Gemini API |
| Gemini 3.6 Flash | `google/gemini-3.6-flash` | Google Gemini API |
| Gemini 3.1 Flash-Lite | `google/gemini-3.1-flash-lite` | Google Gemini API |
| Gemini 2.5 Pro | `google/gemini-2.5-pro` | Google Gemini API |
| Gemini 2.5 Flash | `google/gemini-2.5-flash` | Google Gemini API |
| Gemini 2.5 Flash-Lite | `google/gemini-2.5-flash-lite` | Google Gemini API |
| Mistral Large 4 | `mistral/mistral-large-4` | Mistral API |
| Mistral Small 4 | `mistral/mistral-small-2603` | Mistral API |
| Ministral 3 14B | `mistral/ministral-14b-2512` | Mistral API |
| Ministral 3 8B | `mistral/ministral-8b-2512` | Mistral API |
| Ministral 3 3B | `mistral/ministral-3b-2512` | Mistral API |
| Codestral 25.08 | `mistral/codestral-2508` | Mistral API |
| Muse Wonder 1.0 | `meta/muse-wonder-1.0` | Meta Model API |
| Muse Spark 1.3 | `meta/muse-spark-1.3` | Meta Model API |
| Muse Spark 1.2 | `meta/muse-spark-1.2` | Meta Model API |
| Muse Spark 1.1 | `meta/muse-spark-1.1` | Meta Model API |
| Kimi K2.6 | `moonshotai/kimi-k2.6` | Moonshot AI |
| Grok 4.6 | `xai/grok-4.6` | xAI |
| Grok 4.5 | `xai/grok-4.5` | xAI |
| Grok 4.3 | `xai/grok-4.3` | Castform, xAI |
| Grok Build 0.1 | `xai/grok-build-0.1` | xAI |
| GLM-5.2 | `zai/glm-5.2` | Arcee AI, Z.ai |
| GLM-5.1 | `zai/glm-5.1` | Z.ai |
| GLM-5 | `zai/glm-5` | Z.ai |
| GLM-4.7 | `zai/glm-4.7` | Z.ai |
| Qwen3.7 Max | `qwen/qwen3.7-max` | Alibaba Cloud Model Studio, DeepInfra |
| Qwen3.7 Plus | `qwen/qwen3.7-plus` | Alibaba Cloud Model Studio |
| Qwen3.7 Flash | `qwen/qwen3.7-flash` | Alibaba Cloud Model Studio |
| Qwen3.5 Plus | `qwen/qwen3.5-plus` | Alibaba Cloud Model Studio |
| Qwen3.5 Flash | `qwen/qwen3.5-flash` | Alibaba Cloud Model Studio |
| Command A+ | `cohere/command-a-plus` | OpenRouter |
| Command A | `cohere/command-a` | OpenRouter, Vercel AI Gateway |
| Command R7B (12-2024) | `cohere/command-r7b-12-2024` | OpenRouter |
| Command R (08-2024) | `cohere/command-r-08-2024` | OpenRouter |
| Command R+ (08-2024) | `cohere/command-r-plus-08-2024` | OpenRouter |
| Step 3.5 Flash | `stepfun/step-3.5-flash` | OpenRouter |
| Step 3.7 Flash | `stepfun/step-3.7-flash` | OpenRouter, Vercel AI Gateway |
| Step 5 Preview | `stepfun/step-5-preview` | OpenRouter, Vercel AI Gateway |
| LFM2.5-24B-A2B | `liquid/lfm-2.5-24b-a2b` | OpenRouter |
| LFM2.5-2.6B | `liquid/lfm-2.5-2.6b` | OpenRouter |
| Aion 3.5 Mini | `aion-labs/aion-3.5-mini` | OpenRouter |
| Aion 3.5 | `aion-labs/aion-3.5` | OpenRouter |
| Aion-3.0-Mini | `aion-labs/aion-3.0-mini` | OpenRouter |
| Aion-3.0 | `aion-labs/aion-3.0` | OpenRouter |
| Aion-2.0 | `aion-labs/aion-2.0` | OpenRouter |
| Aion-RP 1.0 (8B) | `aion-labs/aion-rp-llama-3.1-8b` | OpenRouter |
| Mercury 3 | `inception/mercury-3` | OpenRouter, Vercel AI Gateway |
| Mercury 2.5 | `inception/mercury-2.5` | OpenRouter, Vercel AI Gateway |
| Mercury 2 | `inception/mercury-2` | OpenRouter, Vercel AI Gateway |
| Palmyra X5 | `writer/palmyra-x5` | OpenRouter |
| Hy4 | `tencent/hy4` | OpenRouter, Vercel AI Gateway |
| Hy3 preview | `tencent/hy3-preview` | OpenRouter |
| Hy-MT2-1.8B | `tencent/hy-mt2-1.8b` | OpenRouter |
| Hy-MT2-30B-A3B | `tencent/hy-mt2-30b-a3b` | OpenRouter |
| Hy-MT2-7B | `tencent/hy-mt2-7b` | OpenRouter |
| Hunyuan A13B Instruct | `tencent/hunyuan-a13b-instruct` | OpenRouter |
| Devstral 2 2512 | `mistralai/devstral-2512` | OpenRouter |
| Mistral Large 3 2512 | `mistralai/mistral-large-2512` | OpenRouter |
| Mistral Medium 3.5 | `mistralai/mistral-medium-3-5` | OpenRouter |
| Mistral Medium 3.1 | `mistralai/mistral-medium-3.1` | OpenRouter |
| Mistral Medium 3 | `mistralai/mistral-medium-3` | OpenRouter |
| Mistral Small 3.2 24B | `mistralai/mistral-small-3.2-24b-instruct` | OpenRouter |
| Mistral Small 3.1 24B | `mistralai/mistral-small-3.1-24b-instruct` | OpenRouter |
| Saba | `mistralai/mistral-saba` | OpenRouter |
| Mistral Small 3 | `mistralai/mistral-small-24b-instruct-2501` | OpenRouter |
| Mistral Large 2407 | `mistralai/mistral-large-2407` | OpenRouter |
| Mistral Nemo | `mistralai/mistral-nemo` | OpenRouter |
| Mixtral 8x22B Instruct | `mistralai/mixtral-8x22b-instruct` | OpenRouter |
| Qwen3.6 35B A3B | `qwen/qwen3.6-35b-a3b` | OpenRouter |
| Qwen3.6 27B | `qwen/qwen3.6-27b` | OpenRouter |
| Qwen3.5-9B | `qwen/qwen3.5-9b` | OpenRouter |
| Qwen3.5-35B-A3B | `qwen/qwen3.5-35b-a3b` | Castform, OpenRouter |
| Qwen3.5-27B | `qwen/qwen3.5-27b` | OpenRouter |
| Qwen3.5-122B-A10B | `qwen/qwen3.5-122b-a10b` | OpenRouter |
| Qwen3.5-Flash | `qwen/qwen3.5-flash-02-23` | OpenRouter |
| Qwen3 32B | `qwen/qwen3-32b` | OpenRouter |
| Qwen3 Coder 480B A35B | `qwen/qwen3-coder` | OpenRouter |
| Qwen3 Coder 30B A3B Instruct | `qwen/qwen3-coder-30b-a3b-instruct` | OpenRouter |
| Qwen3 235B A22B Thinking 2507 | `qwen/qwen3-235b-a22b-thinking-2507` | OpenRouter |
| Qwen3 Next 80B A3B Instruct | `qwen/qwen3-next-80b-a3b-instruct` | OpenRouter |
| R1 0528 | `deepseek/deepseek-r1-0528` | OpenRouter |
| DeepSeek V3.2 | `deepseek/deepseek-v3.2` | OpenRouter, Vercel AI Gateway |
| DeepSeek V3.1 Terminus | `deepseek/deepseek-v3.1-terminus` | OpenRouter |
| MiniMax M2.7 | `minimax/minimax-m2.7` | OpenRouter, Vercel AI Gateway |
| MiniMax M2.5 | `minimax/minimax-m2.5` | OpenRouter, Vercel AI Gateway |
| MiniMax M2.1 | `minimax/minimax-m2.1` | OpenRouter, Vercel AI Gateway |
| MiniMax M2 | `minimax/minimax-m2` | OpenRouter, Vercel AI Gateway |
| Kimi K3.1 Pro | `moonshotai/kimi-k3.1-pro` | OpenRouter, Vercel AI Gateway |
| Kimi K2.5 | `moonshotai/kimi-k2.5` | OpenRouter, Vercel AI Gateway |
| Kimi K2 Thinking | `moonshotai/kimi-k2-thinking` | OpenRouter |
| Kimi K2 0905 | `moonshotai/kimi-k2-0905` | OpenRouter |
| Qwen3.5 4B | `qwen/qwen3.5-4b` | Castform |
| Grok 4.1 Fast Non-Reasoning | `xai/grok-4.1-fast-non-reasoning` | Castform |
| Sonar (Agent API) | `perplexity/sonar-agent` | Perplexity API |
| Solar Pro 4 | `upstage/solar-pro4-260806` | Upstage |
| Solar Mini 4 | `upstage/solar-mini4-260922` | Upstage |

Claude 4.6 releases remain labeled legacy for verifiable historical cross-cloud coverage. GPT-5.4/mini retain their Azure comparisons; newer GPT-6 identities have separately reviewed OpenAI and Vercel quotes, not automatically inferred AWS/Azure/Vertex quotes. Vercel is the billing gateway, **not an asserted upstream supplier**. Cloud regions, billing locations, tiers, and prompt-length pricing bands remain explicit.

The original successful run recorded **26 offerings across five providers**, and its historical CSV rows are preserved. Coverage and prices will change. These are first-seen observations, **not** provider launch announcements. No historical prices were fabricated: charts start at the first real collection and become more useful over time.

[Historical backfill research](docs/history-backfill.md) maps evidence options across the original 26 indexed provider groups, including past SKUs and historical-only models. Historical discovery is broader than today's reviewed model list, and archive coverage does not establish continuous price history.

The [AWS and DeepInfra follow-up](docs/aws-deepinfra-history-research.md) records deeper version/archive recovery, historical identity rosters and price-difference candidates, with explicit gaps and original billing units. These remain research evidence outside the public catalogs and calculators.

The [historical evidence ledger](docs/historical-evidence-ledger.md) retains selected public evidence across **47 explicitly selected provider groups** after the authorized [recent-provider backfill](docs/recent-provider-history.md), including historical-only identifiers and retirement documents independently of reviewed aliases. Exact source bytes, native assertions and source-bounded coverage live in `data/historical_evidence/`, with immutable SHA-256-addressed gzip assets capped at 16 MiB uncompressed and an ordered atomic manifest. A separate, explicit discovery command stages bounded public downloads; offline import/verification preserves separate retrieval, archive, publication and reported-effective dates. Corrections append references without erasing evidence. Coverage is partial: [the dated expansion report](docs/historical-ledger-expansion.md) separates indexed entries, recovered captures, assertions and unresolved lookups. The authorized [Historical evidence view](docs/dashboard-data-organization.md#historical-public-projection) publishes selected read-only fields through validated, lazy chunks. Raw source bytes, warehouse manifests/segments and arbitrary metadata stay outside the app. Historical evidence remains outside reviewed quotes, live observations and comparison charts. Verify it with `python -m scripts.historical_ledger verify`.

The [archive continuation and pricing audit](docs/historical-backfill-continuation.md) distinguish actual native price fields, document candidates, attributed historical reports and unresolved model/rate mappings. Best-effort reporting preserves conflicts and uncertainty; document counts are not proof of recovered prices or complete provider history. The [target recovery](docs/historical-target-recovery.md) also processes independently witnessed Arquivo.pt and Common Crawl evidence alongside Wayback captures; empty archive lookups do not establish that historical offerings were absent. Licensed, commit-pinned community history datasets remain separate attributed research, with publisher dates and unknown native identities. Public historical chunks use lossless compression when smaller, with separate wire/decoded integrity checks and the same 512 KiB decoded cap; full records and exports remain available.

### Full source-native inventory (separate from comparisons)

Collection scope: **47 provider groups**, with separately reviewed selections across 34 and native-only evidence across 13. The [current provider/model expansion](docs/provider-model-expansion.md) adds 18 bounded public source groups and 66 reviewed identities, with 100 first-observed offerings. Retained reviewed counts include Together, Castform and Hugging Face, whose existing quotes are paused. There are 46 enabled collectors; Castform collection is explicitly stopped. The [2026-10-26 provider review](docs/provider-comparison-expansion.md) added 47 quotes across OpenRouter, Alibaba Cloud Model Studio, Hugging Face Inference, Snowflake Cortex, Cloudflare Workers AI, Databricks, Oracle Cloud Generative AI, Nebius Token Factory, xAI, Z.ai, OVHcloud, Scaleway, MiniMax and DeepSeek. Compare separates USD, EUR, Databricks DBUs and Snowflake AI Credits, with no assumed FX or credit conversion. DeepSeek has an explicit peak/off-peak scenario selector. Complete native catalogs remain comparison-ineligible. Collection never automatically adds dashboard quotes. Gateway routes, credits, DBUs, neurons, native currencies and unpriced offers remain explicit. See [source scopes and collection caveats](docs/collection-expansion.md). No additional credentials are required for these selected public sources.

The [2026-11-04 provider coverage review](docs/provider-coverage-review.md) adds Mistral API, Meta Model API and Moonshot AI, plus 58 explicitly reviewed identities and 84 first-observed offerings. Its dated manifest records the additions and exact official billing sources. Official sources establish prices; model creators, billing providers and served versions remain distinct. The separately authorized [November 5 backfill](docs/recent-provider-history.md) expands the earlier 26-group historical scope to 47 groups.

#### Recent/current-generation models now reviewed

The **2026-10-11** review added **33 canonical identities and 145 first-observed offerings**, without deleting older models or backfilling history. It includes the requested Opus 5.5, Fable 5/5.1, GPT-6.1 Sol, GPT-6 Luna and GPT-6 Astra, plus the additional families/version-specific variants in the complete table above. This is a selected recent/current-generation expansion, **not a claim that every new model or provider route has been reviewed**. A family's newest collected version need not have launched recently; observation dates are not release dates.

`catalog/aliases.yaml` now binds each new identity to explicit **reviewed provider/source IDs**. Recognition of the same model elsewhere is not permission to publish that source's price. For example, Novita's tiered MiniMax M3 pricing and newer cloud meters remain native-only pending their own billing review. Fast/Highspeed, Decisions, Pro, dated versus mutable releases, embeddings, ASR and multimodal-only products are not merged by name. Vercel quotes keep explicit Standard/Flex/Priority prompt bands; Fast, ultrafast, regional and Batch variants stay native-only.

The captured version is **GPT-6 Luna**, not `gpt-6.1-luna`. API pricing is separate from ChatGPT subscription access. Mythos 5.1 is labeled limited availability, and Gemini 3.1 Pro is Preview; a published price does not guarantee account access. See [the review scope, primary evidence and deliberate exclusions](docs/reviewed-model-review.md).

#### All collected provider groups

All **47 provider groups** have bounded native evidence; **34** also have selected retained reviewed offerings. Product/document scopes for Adobe and Baidu are explicitly limited and unpriced. Native collection and model creators do not establish comparable billing quotes. Together’s current comparisons remain paused while free document collection continues. Castform collection and current comparisons are stopped; its retained directory/history remain available. The table describes retained layers, not active collection permission. Review is at the exact model/billing-scope level; unselected native records stay outside Compare. These are billing/source groups, not model creators or inferred upstream suppliers. Google Gemini API means the Gemini Developer API, separate from Vertex AI billing. Microsoft Foundry's reviewed quotes are Azure OpenAI offerings; its native meter inventory has broader scope.

| Provider group | Collector ID | Coverage |
| --- | --- | --- |
| Adobe Firefly API | `adobe` | Native inventory only |
| AI21 | `ai21` | Native inventory only |
| Alibaba Cloud Model Studio | `alibaba` | Reviewed comparisons + native inventory |
| Amazon Bedrock | `bedrock` | Reviewed comparisons + native inventory |
| Anthropic API | `anthropic` | Reviewed comparisons + native inventory |
| Arcee AI | `arcee` | Reviewed comparisons + native inventory |
| Baidu Qianfan | `baidu` | Native inventory only |
| Black Forest Labs | `blackforestlabs` | Native inventory only |
| BytePlus ModelArk | `byteplus` | Native inventory only |
| Castform | `castform` | Reviewed comparisons + native inventory |
| Cerebras | `cerebras` | Reviewed comparisons + native inventory |
| Cloudflare Workers AI | `cloudflare` | Reviewed comparisons + native inventory |
| Cohere | `cohere` | Native inventory only |
| Databricks | `databricks` | Reviewed comparisons + native inventory |
| DeepInfra | `deepinfra` | Reviewed comparisons + native inventory |
| DeepSeek | `deepseek` | Reviewed comparisons + native inventory |
| ElevenLabs | `elevenlabs` | Native inventory only |
| Fireworks | `fireworks` | Reviewed comparisons + native inventory |
| Google Gemini API | `gemini` | Reviewed comparisons + native inventory |
| Google Vertex AI | `vertex` | Reviewed comparisons + native inventory |
| Groq | `groq` | Reviewed comparisons + native inventory |
| Hugging Face Inference | `huggingface` | Reviewed comparisons + native inventory |
| Ideogram | `ideogram` | Native inventory only |
| Meta Model API | `meta` | Reviewed comparisons + native inventory |
| Microsoft Foundry (Azure OpenAI) | `azure` | Reviewed comparisons + native inventory |
| MiniMax | `minimax` | Reviewed comparisons + native inventory |
| Mistral API | `mistral` | Reviewed comparisons + native inventory |
| Moonshot AI | `moonshot` | Reviewed comparisons + native inventory |
| Nebius Token Factory | `nebius` | Reviewed comparisons + native inventory |
| Novita | `novita` | Reviewed comparisons + native inventory |
| OpenAI API | `openai` | Reviewed comparisons + native inventory |
| OpenRouter | `openrouter` | Reviewed comparisons + native inventory |
| Oracle Cloud Generative AI | `oracle` | Reviewed comparisons + native inventory |
| OVHcloud AI Endpoints | `ovhcloud` | Reviewed comparisons + native inventory |
| Perplexity API | `perplexity` | Reviewed comparisons + native inventory |
| Runway | `runway` | Native inventory only |
| Scaleway Generative APIs | `scaleway` | Reviewed comparisons + native inventory |
| Snowflake Cortex | `snowflake` | Reviewed comparisons + native inventory |
| Stability AI | `stability` | Native inventory only |
| StepFun | `stepfun` | Native inventory only |
| Telnyx Inference | `telnyx` | Native inventory only |
| Together AI | `together` | Reviewed comparisons + native inventory |
| TypeSafe | `typesafe` | Native inventory only |
| Upstage | `upstage` | Reviewed comparisons + native inventory |
| Vercel AI Gateway | `vercel` | Reviewed comparisons + native inventory |
| xAI | `xai` | Reviewed comparisons + native inventory |
| Z.ai | `zai` | Reviewed comparisons + native inventory |

Native model/route/flavor identities can be enumerated in the dashboard's **Models → Collected** directory or `catalog/models.json` public projection. All selected evidence, including non-model meters, SKUs and document rows, is in the per-provider catalogs and **Providers → Export filtered records**. Those are source-scoped listings—not an additional deduplicated canonical model list. Their volatile totals are not the reviewed baseline above.

`data/provider_catalogs/<provider>.json` stores the complete selected catalog as a common source-native record schema: model IDs, meters, SKU dimensions, document rows, native billing rules/expressions, currency, units, regions, tiers, effective dates and relevant metadata. No dashboard alias filter is applied. Numerical monetary amounts are decimal strings; units are only attached when the source establishes them. Complex formulas, conditional schedules, native billing integers, ambiguous units and qualitative prices remain explicit—not guessed into USD/token rates. Document-row IDs are source-local identifiers, not canonical model equivalence. See [the inventory schema and retention policy](docs/data-collection.md).

This is **storage normalization**, not universally comparable cost normalization. Every native row stays `comparison_eligible: false`, even when its amount is structured or it links to a reviewed model. Reviewed comparisons use separately curated offering/price files; discovery never promotes native rows into those files. The Providers view exposes selected public evidence without promoting native rates into the calculator. Sources are scoped listings, not proof of exhaustive commercial availability; existing AWS/Azure regions remain unchanged. Native record/listing counts are evidence counts, not unique-model or comparable-price counts. See [dashboard organization and projection rules](docs/dashboard-data-organization.md).

Known limits remain explicit: the OVHcloud native API currency is unverified; Snowflake PDF cells/table alignment are not curated model-to-rate mappings; gateway listings do not identify unverified supplier endpoints. The comparison landing page downloads no native assets. Public native data uses schema-2 manifests for directories/providers and lossless schema-3 compact history manifests, with schema-2 histories still readable. Immutable SHA-256-addressed chunks remain capped at **512 KiB uncompressed**. Provider browsing loads compact search indexes, not complete billing payloads; evidence loads on selection/export, and history loads only on request. Pagination limits event-page downloads, while explicit complete exports and full-history searches can still fetch many chunks. Counts, hashes and byte sizes are validated; failures never produce partial successful exports.

The [November 13 collection investigation and operator decision](docs/pricing-sources.md#november-13-collection-investigation-issue-35) repairs Kimi's plain serialized model labels and OVHcloud's prefix-EUR card layout without changing reviewed quote fields. The user subsequently approved excluding only Arcee's exact `deepseek/deepseek-v4-pro-0813` and `zai-org/glm-5.2` served IDs from current quotes/completeness requirements and comparisons; the other three tracked bindings remain mandatory. Castform collection/current comparisons are stopped after bounded official-source research found no replacement token-pricing feed; its current GPU-hour product is not converted into token prices. `config/provider_policies.json` records these decisions. Source checks, prices, history, native evidence and availability flags stay retained; disabled collection does not create a healthy check, and possible retirement is not asserted. Resumption requires separate source review.

The user approved exact Vercel exclusions for `nvidia/nemotron-3-nano-30b-a3b` on [November 14](docs/pricing-sources.md#november-14-vercel-source-conflict-issue-38), `inception/mercury-2`, `inception/mercury-2.5` and `minimax/minimax-m2` on [November 19](docs/pricing-sources.md#november-19-collection-investigation-issue-46), `minimax/minimax-m2.7` on [December 22](docs/pricing-sources.md#december-22-collection-investigation-issues-106-through-111), and `inception/mercury-3` and `moonshotai/kimi-k2.7-code` on [December 30](docs/pricing-sources.md#december-30-collection-investigation-issues-117-through-128). The exclusions apply to current Vercel quotes, completeness checks and comparisons. Other bindings remain mandatory. Other billing sources and the original quotes, history, native evidence and availability flags are preserved. Retirement is unconfirmed, and reappearance requires separate source review.

The November 20 approval excludes xAI's exact `grok-build-0.1` binding from current quotes, completeness checks and comparisons. Both historical prompt bands and the original observations remain retained. The other four xAI bindings remain mandatory. See the [November 24 collection investigation](docs/pricing-sources.md#november-24-collection-investigation-issue-59).

The November 25 approval pauses the five retained Hugging Face comparisons routed through Novita. Hugging Face still refreshes its public native catalog. The five historical quotes and their offering identities remain available for inspection. Direct Novita comparisons continue to use Novita’s own model API. See the [November 25 collection investigation](docs/pricing-sources.md#november-25-collection-investigation-issues-61-and-62).

The November 24 Upstage quarantine applies to the existing Solar Pro 4 and Solar Mini 4 quotes. Collection retains their published USD list rates and original offering identities. The scope flag excludes the quotes from workload estimates and cheapest-price results. Promotional and Contributor pricing remains source-native. See the [Upstage source investigation](docs/pricing-sources.md#november-24-collection-investigation-issue-59).

The December 1 approvals exclude direct Anthropic Claude Sonnet 4.5, Gemini Developer API 2.5 Pro and 2.5 Flash, and Mistral Codestral 25.08 from current quotes and comparisons. Their historical prices and identities remain available. Other billing sources and exact bindings remain independently tracked. Nebius's reviewed DeepSeek V4 Pro 0813 remains required even during a provider error. The Upstage Solar Mini 4 quote stays quarantined and requires evidence for its pinned snapshot through its announced December 30 KST sunset. See the [December 1 collection investigation](docs/pricing-sources.md#december-1-collection-investigation-issues-69-and-70).

MiniMax publishes its reviewed M3 rates in the Legacy Models section. Upstage routes its unpinned Solar Mini 4 aliases to Solar Mini 4.5, while the reviewed quote stays tied to the dated Mini 4 snapshot. See the [December 4 collection investigation](docs/pricing-sources.md#december-4-collection-investigation-issue-74).

The December 14 approval excludes OpenAI's six models shut down on December 11, 2026 (`gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro`, `o3` and `o3-pro`) from current direct quotes and comparisons while retaining their original quotes, identities, history, native evidence and availability flags; all 21 remaining tracked OpenAI models remain required. The same update repairs Alibaba wording changes while keeping Singapore `Global` sibling deployment-scope rows native-only, accepts Anthropic's updated Mythos support link, and validates Snowflake Table 6(b)'s split 5-minute/60-minute cache-write columns with cache writes remaining excluded from estimates. A follow-up December 14 review updates DeepSeek's reviewed `deepseek-flash` served version from `DeepSeek-V4.1-Flash-1017` to `DeepSeek-V4.1-Flash-1214` with unchanged rates and peak/off-peak schedule. See the [December 14 collection investigation](docs/pricing-sources.md#december-14-collection-investigation-issues-72-through-92) and [DeepSeek official API evidence](docs/pricing-sources.md#deepseek-official-api-evidence).

The December 16 approval excludes `gemini-4-argon` from Gemini Developer API direct quotes and comparisons after Google deprecated it and auto-routed existing projects to `gemini-4-carbon` effective December 15, 2026, while retaining its original quote, identity, history, native evidence and availability flag; all six remaining tracked Gemini models (11 offerings) stay required, and the collector repairs Google's switch to `{#slug}` headings and embedded HTML tables for both reviewed quotes and native heading scopes. The same update repairs OpenAI's reworded 272,000-input-token boundary line, Meta's Standard-only two-column tables after Contributor mode left Model API on December 16, and Upstage Solar Pro 4's updated list-price promotional-discounts link while keeping both Upstage quotes quarantined. For Snowflake Cortex, where the December 16 Consumption PDF removed per-row Preview footnote `5` markers across Table 6(b), the collector validates bare model rows against Snowflake's official `model-availability.md` Cortex Inference witness (`claude-opus-5-5` as GA, `glm-5.3` and `kimi-k3` as Public Preview) while preserving exact offering IDs and AI Credit rates. See the [December 16 collection investigation](docs/pricing-sources.md#december-16-collection-investigation-issues-96-through-99).

The December 22 approval excludes exact `minimax/minimax-m2.7` from Vercel AI Gateway quotes, completeness checks and comparisons after Vercel's public pricing API omitted it and its per-model endpoints route returned HTTP 404 while its model page continued advertising it; original quotes, identities, history, native evidence and availability flags stay retained, all 40 remaining tracked Vercel models remain required, and OpenRouter tracks `minimax/minimax-m2.7` independently. The same update repairs Moonshot AI's serialized Kimi table reader after Kimi added a fourth K3 model row (`kimi-k3.2-flash`), capturing the new row as native-only while preserving all three reviewed Moonshot quotes and fail-closed table checks. See the [December 22 collection investigation](docs/pricing-sources.md#december-22-collection-investigation-issues-106-through-111).

The December 23 update scopes Perplexity's Agent API reviewed quote reader to the `## Available Models` section after Perplexity added a separate non-pricing `## Reasoning effort` HTTP-400 validation table listing `perplexity/deepseek-v4-pro-0813`; all five reviewed Perplexity quotes and fail-closed pricing-table checks remain unchanged while native inventory continues capturing the full document. See the [December 23 collection investigation](docs/pricing-sources.md#december-23-collection-investigation-issues-113-through-115).

The December 30 update repairs Vercel's native inventory adapter for Vercel `kind: "router"` catalog entries (such as `vercel/auto`) that omit `pricing`, recording them strictly as unpriced native-only rows (`comparison_eligible: false`, never free) while keeping non-router rows and reviewed quotes fail-closed. The same December 30 operator approval excludes exact `inception/mercury-3` and `moonshotai/kimi-k2.7-code` from Vercel AI Gateway quotes, completeness checks and comparisons (all 38 remaining tracked Vercel models stay required; DeepInfra and Moonshot AI track Kimi K2.7 Code independently) and excludes exact `solar-mini4-260922` from Upstage after its documented December 30, 2026 (KST) deprecation date (keeping `solar-pro4-260806` required and quarantined). Original identities, quotes, history, native evidence and availability flags remain retained, and resumption requires separate source review. See the [December 30 collection investigation](docs/pricing-sources.md#december-30-collection-investigation-issues-117-through-128). A follow-up December 30 layout repair updates Snowflake's Table 6(b) PDF reader for the Effective December 29, 2026 Consumption Table's inline-top six-column header (with verified `(5-minute)`/`(60-minute)` alignment) and page-split general Previews clause across consecutive pages while preserving all three reviewed AI Credit quotes and release-stage checks; see the [December 30 Snowflake PDF layout repair](docs/pricing-sources.md#december-30-snowflake-pdf-layout-repair-issue-130).

The November 19 decision also pins reviewed OVHcloud GPT-OSS 120B and 20B quotes to the official Ireland EUR cards. The native API currency remains unverified. See [the source investigation](docs/pricing-sources.md#november-19-collection-investigation-issue-46).

`provider_inventory.json` indexes current catalogs. `inventory_history/manifest.json` orders immutable gzip history segments capped at **16 MiB uncompressed**. They retain first discoveries, meaningful record/billing-condition changes and verified compact observations; identical model lists with reordered JSON or changed HTML scripts do not create versions. The original pre-compaction ledger is archived losslessly in bounded segments, with checksums and executable replay verification. See [the reversible history migration and commands](docs/native-history-compaction.md). Parallel collection forks with colliding revision-derived IDs retain a checksummed complete original manifest and unchanged segments outside public projections; the published production history stays authoritative. `collection_checks.jsonl` retains small success/failure check records. Source-row absence is recorded as “no longer listed”, not an inferred vendor delisting. Existing curated CSV observations and all pre-existing raw source files are preserved unchanged; new unchanged daily observations are no longer appended.

For verified **latest, unbounded Google Cloud Billing SKU requests**, rolling `pricingInfo.effectiveTime` values are observation provenance—not new tariffs. Exact timestamps are retained compactly in the inventory index/check ledger as a common value plus per-record exceptions, alongside source hashes. Timestamp-only changes do not append full SKU records, advance semantic revisions or rewrite current catalogs. Genuine rates, rules, scope and effective dates still create history; explicit time ranges, schedules and unconfirmed future timestamps are not ignored. Past as-of values older than the API's advertised 12-hour age are retained exactly with an explicit timing-warning count—not promoted into fresh billing dates. Public provider details reconstruct the exact latest captured timestamps. Ordinary collection upgrades legacy fingerprints once without inventing events or reinterpreting unmarked history. A separately authorized, audited compaction retrospectively stores **proven timestamp-only** legacy events as compact state references plus their exact observation/source timestamps and provenance. Both historical request scopes must be established; uncertain cases and genuine changes remain full events. Original IDs/values are reconstructible, and the entire original ledger remains byte-recoverable from its lossless archive. See [the source-specific retention policy](docs/data-collection.md#google-latest-price-observations).

New raw public-source responses may be written as gzip files with `--response-dir`; scheduled collection uploads them as Actions debugging artifacts expiring after **7 days**, never permanent Git blobs. Authenticated model-catalog responses are not uploaded. Existing `provider_sources/` is a read-only legacy archive, referenced explicitly in the migrated index. One early legacy JSON artifact predates exact-body storage; it is not independently byte-rehashable.

With `--archive-lookups`, changed public-document catalogs receive best-effort Wayback references. A capture is “verified” only if its exact target and fetched source-body hash match; nearest-date captures with different contents remain `content_mismatch`, and outages/missing captures remain `unavailable`. No keys, authenticated responses or assembled API feeds are submitted to Archive.org. Capture time and observation time remain distinct. Original inventory/history files and raw archives are not copied by Vite. It generates validated, read-only public catalog projections: a lightweight index and lazy model listings, provider details, histories, and separate change feeds. The comparison landing page does not download the warehouse.

## Official sources and parsing

| Provider | Source | Parser notes |
| --- | --- | --- |
| DeepInfra | [Public model API](https://api.deepinfra.com/models/list) | Cents/token × 10,000 → USD/1M. Published cache/tier multipliers are retained; precision/context come from API fields. |
| Novita | [Public model API](https://api.novita.ai/v3/openai/models), [pricing page](https://novita.ai/pricing) | Uses explicit `price_per_m_decimal` USD values, **not** similarly named integer billing-unit fields. |
| Together AI | [Free serverless docs](https://docs.together.ai/docs/serverless-models) / retained [List Models API adapter](https://docs.together.ai/reference/models) | Currently document-inventory-only; reviewed comparisons paused without deleting historical quotes or claiming vendor unavailability. No API key/deposit required or used. The retained API parser supports explicit USD/1M text rates only if resumption is separately reviewed. |
| Fireworks | [Serverless catalog API](https://github.com/fw-ai/fireconnect/blob/main/packages/setup-cli/lib/fireworks/models.mjs) / [pricing docs fallback](https://docs.fireworks.ai/serverless/pricing) | Complete paginated `/v1/serverless/models` without a coding-only filter. Per-mode input/cache/output SKUs with explicit `1M tokens` units; Standard and Priority quoted, Fast/Spot retained raw. Requires `FIREWORKS_API_KEY`. |
| Groq | [Supported model Markdown](https://console.groq.com/docs/models.md) | Fetches official machine-readable `.md` rather than HTML. “Contact Sales” entries are excluded, never assigned invented list prices. Models API metadata does not contain prices. |
| OpenAI API | [Official pricing](https://developers.openai.com/api/docs/pricing) | Official `.md` Standard tables with validated named columns and scoped USD/1M denominator, including GPT-5.4 mini's compact table. Retained pinned GPT-5.4 releases/exact GPT-6 IDs and 272K bands; current explicitly labelled cache writes use the reviewed **30-minute** scope, never 12-hour or Batch/Fast rates. Historical unqualified write retention remains unverified. |
| Anthropic API | [Official pricing](https://platform.claude.com/docs/en/about-claude/pricing) | Base-input/output and distinct cache-read/5-minute cache-write rates; explicit Haiku 5.5 100K bands and Mythos limited availability. First-party global endpoint. |
| Google Gemini API | [Official paid pricing](https://ai.google.dev/gemini-api/docs/pricing) | Paid Standard/Priority/Flex tables, not free or Batch tiers. Introductory prices selected by UTC date; token-hour cache storage is not a cache token rate. |
| Google Vertex AI (GCP) | [Cloud Billing Catalog API](https://docs.cloud.google.com/billing/v1/how-tos/catalog-api) + [official pricing](https://cloud.google.com/vertex-ai/generative-ai/pricing) | With `GOOGLE_CLOUD_BILLING_API_KEY`, discovers Vertex service and archives every public USD SKU, unit, region and tiered price. Reviewed dashboard quotes retain semantic document tabs: Gemini global/non-global tiers and dated promotions; Claude Global only. No speculative SKU-to-model mapping. |
| Amazon Bedrock (AWS) | [Official pricing](https://aws.amazon.com/bedrock/pricing/) and public AWS Price List feeds | `AmazonBedrock` and `AmazonBedrockFoundationModels` US East (N. Virginia) catalogs. Explicit USD/1K or USD/1M units; Bedrock Runtime, global/regional Claude quotes, no inferred first-party pricing. |
| Vercel AI Gateway | [Public model catalog](https://ai-gateway.vercel.sh/v1/models) / [field semantics](https://vercel.com/docs/ai-gateway/sdks-and-apis/rest-api) | Explicit source-bound language identities only. USD/token × 1,000,000; half-open integer prompt ranges, separately published Standard/Flex/Priority prices. Default gateway route, not an inferred upstream endpoint; full native rules remain available. |
| Microsoft Foundry (Azure) | [Public USD retail meters](https://prices.azure.com/api/retail/prices) | Complete East US `Foundry Models` service inventory, including Azure OpenAI and other Azure-metered model families. All published units/capacity/reservation meters are retained natively. Dashboard quotes remain reviewed OpenAI consumption USD/1M groups: Global/US Data Zone and Standard/Priority/long-context; Batch, reservations and provisioned units are not calculator quotes. Marketplace-only partner prices and Foundry Tools are outside this feed. |

Every observation includes the official URL, UTC timestamp, currency, and SHA-256 of its source payload. Multi-feed/page collectors hash the complete assembled JSON response. Sources can change layout: parsers fail closed on ambiguous units, invalid rates, unsupported price tables, or an empty tracked snapshot. Fixture tests cover each parser without making network requests.

Google moved Claude rates to its separate [Partner Models Pricing page](https://cloud.google.com/model-garden/partner-models/pricing). Vertex collection fetches both official documents, binds each reviewed quote to its actual page and retains both documents in transient source evidence/native inventory. Missing or invalid required pages fail the reviewed snapshot while preserving independently valid API/native evidence and last-good quotes. Vertex's regional Claude tables currently contain conflicting unlabeled input/output rows, so the collector conservatively excludes them rather than guesses. The unambiguous Global Claude tab is tracked, including its four-column layout and six-column layout with separate 200K/100K prompt bands. Reviewed Claude 4.x quotes use only the explicitly labeled USD/1M-token 200K columns; a tracked model acquiring 100K-band prices fails closed pending review. Other regions and provider offerings are not claimed to be exhaustive. Model-version/capacity references are linked from the model selector; cloud endpoint capacities stay unverified when the source does not establish them.

### Failure and availability policy

- Each provider snapshot is fully validated **before** modifying data.
- A failed provider retains its last good prices and records the error in `status.json`.
- Observations over 48 hours old and failed collectors are explicitly marked in the UI.
- Removal detection applies only to successful full public catalogs (DeepInfra, Novita). Authenticated Together/Fireworks catalogs can be visibility-scoped, and document fallbacks are not equivalent full availability catalogs. They and all native/cloud pricing collectors remain conservative about removals.
- Empty snapshots never retire all offerings. If a provider removes its last tracked model, manual verification is needed; the collector will report failure rather than infer a mass delisting.
- New/removed/restored offerings, metadata changes, and price changes have distinct events. Missing cache prices are `null`, never zero.
- Curated history appends only first observations and actual price changes, including intraday changes/reverts. Freshness is updated separately in latest prices/status and check logs. Old CSV rows remain unchanged.
- `--strict` returns nonzero if **any** provider fails; otherwise a partial collection succeeds if at least one provider succeeds. All-provider failure always returns nonzero.

```bash
python -m scripts.collect --provider novita --provider deepinfra
python -m scripts.collect --dry-run --strict
python -m scripts.collect --data-dir /tmp/price-watch-experiment
```

Do not run concurrent collectors on the same directory. Unix runs also use a file lock; the workflow has a concurrency guard.

## Calculation assumptions

`input tokens` includes the cached portion. For per-million rates within the selected USD/EUR/DBU/AI Credit billing basis:

```text
cached_input   = input_tokens × cache_hit_percent / 100
uncached_input = input_tokens − cached_input

cost_per_request = (
    uncached_input × input_rate
  + cached_input × (cache_read_rate, or input_rate if unpublished)
  + output_tokens × output_rate
) / 1,000,000

cost_per_million_requests = cost_per_request × 1,000,000
workload_cost            = cost_per_request × number_of_requests
```

Cache-write fees are visible but **not** included; the calculator assumes an already-populated cache. First-party Anthropic and existing reviewed Claude cloud cache-write quotes use a **5-minute TTL**; 1-hour writes are not mixed in. For current OpenAI tables that explicitly separate write durations, the user-reviewed cache-write component is **30-minute retention**; 12-hour rates stay native-only. This does not assign a TTL to historical unqualified observations. Other sources' cache-write TTLs are not assumed equivalent when unpublished; quote notes retain that uncertainty. Cache storage per token-hour, grounding, and server-side tool fees are excluded.

Prompt-price bands use the **entire input, including cached tokens**. GPT-5.4 and the reviewed GPT-6 versions use short pricing through 272,000 input tokens and long pricing above that. Haiku 5.5 splits through/over 100,000; Gemini 3.1 Pro Preview splits through/over 200,000. Gateway intervals use their explicit source boundaries, not copied first-party prices. Inapplicable bands have no estimate and cannot win. Known combined context checks include input **plus** output; known output caps are checked separately. Gemini's documented 1,048,576 input / 65,536 output limits are separate and are not fabricated into a combined context window. Unknown cloud endpoint capacities remain explicitly unverified, not assumed unlimited.

Gemini 3.8 Flash's introductory pricing is observed through December 31, 2026; collectors switch to the explicitly published January 1, 2027 rates on that UTC date, without backfilling future or past observations. There is no latency/quality equivalence claim, tax estimate, negotiated pricing, credit accounting, or inferred batch discount.

## Storage and architecture

```text
catalog/models.yaml           canonical models
catalog/aliases.yaml          exact manually reviewed aliases and provider/source quote bindings
providers/*.py                independent official-source parsers
scripts/normalize.py          canonical IDs, validation, stable offering IDs
scripts/detect_changes.py     event generation
scripts/collect.py            collection + storage + failure handling
scripts/catalog_inventory.py  source-native catalog adaptation
scripts/inventory_retention.py semantic state versus compact source observations
scripts/extended_inventory.py source-native inventory adaptation
scripts/dashboard_projection.ts validated read-only public native projections
scripts/ci_failure_issue.py   trusted no-AI issue handoff controller

data/models.json              generated model catalog
data/offerings.json           current offering metadata, including inactive offerings
data/latest_prices.json       last successful price for every known offering
data/price_history.csv        append-only history of record
data/price_history.json       derived browser-friendly history cache
data/changes.json             append-only, deduplicated event feed
data/status.json              run time, curated coverage, errors, response hashes
data/provider_inventory.json  latest successful full-inventory index
data/provider_catalogs/       current full source-native pricing records
data/inventory_history/manifest.json ordered bounded warehouse history
data/inventory_history/segments/ immutable native events + compact observations
data/inventory_history/archive/ lossless original pre-compaction ledger
data/inventory_history/proofs/  historical request-scope witnesses
data/collection_checks.jsonl  small success/failure check ledger
data/provider_sources/        pre-existing, read-only legacy source snapshots

dashboard/src/                static React app
.github/workflows/collect.yml  daily observations (06:17 UTC)
.github/workflows/deploy.yml   GitHub Pages build + deploy
.github/workflows/ci.yml       tests + typecheck + production build
.github/workflows/failure-issues.yml no-AI main-branch CI/collection failure tickets
.github/workflows/self-heal.yml legacy opt-in paid parser recovery (disabled)
.github/workflows/inspect-fireworks.yml manual collector-only structure diagnostic
AGENTS.md                     contributor/agent guardrails and documentation contract
```

Vite also generates `publication.json` with collection time, build time, exact snapshot SHA when supplied, and publication mode. Build time is **not** deployment time or fresh price verification. The dashboard labels both times separately and rejects mismatched snapshots. Pause policies are bundled from `config/provider_policies.json` and included in reviewed JSON exports. No runtime GitHub/provider request is needed.

Vite publishes an explicit allowlist: the seven reviewed/health files (`models.json`, `offerings.json`, `latest_prices.json`, `price_history.json`, `price_history.csv`, `changes.json`, `status.json`) **plus generated public native projections and publication metadata**. `scripts/dashboard_projection.ts` validates and selects public fields without rewriting the warehouse, source hashes, aliases, or reviewed prices.

Generated public native paths (build/dev assets, not committed `catalog/` authority files):

```text
catalog/index.json                    provider + coverage summary (schema 2)
catalog/models.json                   collected-listing chunk manifest
catalog/providers/<provider>.json     notes/provenance + index/evidence manifests
catalog/history/<provider>.json       provider observation-batch manifest
catalog/changes/{price,rule,catalog}.json category observation-batch manifests
catalog/chunks/<sha256>.json           immutable bounded index/evidence/event chunks
```

The Coverage view loads only the small summary index. Models, Providers and native Changes lazy-load their manifests and required chunks. Search operates over every indexed identity/scope/unit/currency/modality, not just displayed rows; complete billing expressions and metadata remain in record evidence and complete filtered exports. Public chunked delivery changes neither warehouse storage nor historical classification. The separate, explicitly authorized [warehouse compaction](docs/native-history-compaction.md) supplies verified observation-only annotations to the read-only projector; it does not discard original observations. Original warehouse JSON/JSONL, raw or authenticated responses, legacy source archives, credentials and collector scripts are **not** copied wholesale into the public app. Reviewed and native exports remain separate. See [asset schemas, paging and failure semantics](docs/dashboard-data-organization.md).

Real-data projection tests enforce a **128 KiB uncompressed performance budget** for every native provider/category history manifest. Lossless tuple encoding removes repeated batch metadata and chunk-path prefixes when smaller, preserving every batch ID, timestamp, count and chunk reference. Legacy inline histories remain readable; no events or warehouse files are changed. Immutable data chunks retain their separate **512 KiB** limit and integrity checks.

There is no application backend or SQL database: versioned files in Git are the data store. Vite's development asset middleware is not a production collection API. `PAGES_BASE_PATH` supports project Pages, user Pages, or another static subdirectory. The static dashboard fetches published files at runtime; Refresh reloads those files and never invokes collectors.

### Add a model or provider

Follow [AGENTS.md](AGENTS.md) and keep inventory discovery separate from economic curation:

- **Reviewed model/offer:** explicitly review identity, price basis and scope; edit `catalog/models.yaml` / `catalog/aliases.yaml` only for verified canonical relationships. New entries require `reviewed_sources` with exact provider/source IDs; a global identity alias alone never authorizes a quote from another source. Do not merge thinking/instruct versions or infer aliases by substring. Update the relevant reviewed parser/normalizer and regression fixtures.
- **Provider/source collection:** add or extend a collector and register it in `scripts/collect.py`. Reviewed providers use their individual `providers/*.py` modules and `scripts/catalog_inventory.py`; expanded sources use `providers/expanded.py` and `scripts/extended_inventory.py`, with Vercel's separate explicit quote adapter in `providers/reviewed_inventory.py`. Native records must remain comparison-ineligible.
- **Presentation:** add provider metadata/color/access labels in `dashboard/src/lib/data.ts` and extend public projection/schema handling only with explicitly whitelisted evidence. Preserve original units, currencies, formulas, conditions and unknowns.
- **Verification and documentation:** add fixtures/tests, use a provider-scoped strict **dry-run** first, review scope/economic changes, then use a legitimate strict collection for data writes. Update this README and the relevant guides in the same change. Only mark a catalog authoritative when its scope supports absence-based availability detection; source absence alone is not vendor delisting.

## Tests and production build

```bash
npm run check                # TS unit tests, Python unit tests, typecheck, build
npx playwright install chromium
npm run test:e2e             # real-browser flows, downloads, failures, mobile, dark mode
npm run preview             # serves the production build on :4173
```

For `npm run check`, first activate a Python virtual environment with `requirements.txt` installed; npm invokes `python3` from `PATH`. `npm test` runs frontend unit tests, `npm run test:collectors` runs the Python suites, and `npm run build` runs TypeScript checking and the Vite production build. Install Chromium before browser checks; hosted CI also installs its system dependencies. Node's built-in TypeScript stripping runs the check/browser entrypoints; no additional runner dependency is required.

`npm run check` reconstructs the complete historical corpus once. Tests generate
verified native/historical public assets in a temporary directory; the production
build reuses them only within that invocation, after checking the exact commit,
actual input bytes, tool versions, output hashes, complete schemas and references.
Changed inputs or corrupt assets fail the check. Scratch files are deleted when
it exits; no projection cache is restored across CI runs. Standalone `npm test`,
`npm run build` and development still verify their own inputs.

`npm run test:e2e` serves the existing production `dist/` with Vite preview, using
its actual `PAGES_BASE_PATH` (including project Pages subdirectories). Run
`npm run check` or `npm run build` first. A private build receipt under
`node_modules/.cache/token3/` binds source inputs, the base path and every output
file; missing/stale/modified builds are rejected before browser startup. That
receipt and projection scratch files never enter `dist/`. Identical historical
PDFs reuse bounded in-memory page text keyed by source hash and extractor/parser
versions; each capture still verifies its own archive witness and digest.

CI and Pages retain the approved 75-minute ceiling. The historical verifier and
full-corpus test setup retain their separate 15- and 20-minute bounds; preview
startup has a one-minute bound. Publishing gates and authorization requirements
are unchanged.

Browser screenshots and failure traces go to ignored `test-results/`. Browser checks include WCAG 2.1 AA automated accessibility checks. Unit tests cover cost arithmetic, missing prices, scope/units/identity safety, atomicity/history, parser regressions, native projections/exports/change classification, retained coverage versus health, and automation provenance/redaction/deduplication. Documentation tests check local links, advertised npm commands, retained coverage counts and documented workflow gates. These run inside `npm run check` and collection preflight without an external service.

On older Linux distributions unsupported by the latest Playwright installer, use an existing compatible Chromium executable:

```bash
PLAYWRIGHT_CHROMIUM_EXECUTABLE=/path/to/chrome npm run test:e2e
```

```bash
PAGES_BASE_PATH=/token3/ npm run build
```

`dist/` can be deployed to any static host. No secrets are required for the build or dashboard; optional pricing API credentials are collector-only. Fonts are self-hosted with system-font fallbacks; the dashboard makes no third-party runtime requests. Prices and fonts are served locally from the built artifacts.

## Collection-first GitHub setup

The selected production repository is **`yogenpro/token3` (public)**. Collection runs at **06:17 UTC daily**, with manual dispatch available. The collection workflow uses pinned action commits, read permissions by default, content-write permission only for its trusted collection job, a 20-minute timeout, and a concurrency guard. It commits independently valid provider updates/check health even on a partial collector failure, retains last-good data for failures, then marks the run failed. Do not remove the final **Surface collector failures** step.

| Workflow | Current operating mode |
| --- | --- |
| `collect.yml` | Daily schedule and deliberate manual strict collection; collector-only credentials where configured. |
| `ci.yml` | Main-branch push, PR and manual tests/typecheck/build/browser checks. |
| `failure-issues.yml` | Enabled (`ENABLE_FAILURE_ISSUES=true`); default-branch CI/collection failures only; issue-write permission, no code writes or AI. |
| `self-heal.yml` | Disabled (`ENABLE_SELF_HEALING=false`); the legacy opt-in API repair/review/merge path is not the selected operating mode. |
| `deploy.yml` | Main-only releases at the dispatch SHA (standing release authorization once merged to `main`), plus a reusable post-collection path at the exact pushed SHA. `ENABLE_PAGES=true`; automatic data-only publication additionally uses `ENABLE_COLLECTION_PUBLISH=true`. Unreleased non-data changes require a `main` `deploy.yml` dispatch. |
| `inspect-fireworks.yml` | Optional manual authenticated catalog-structure diagnostic; no inference or pricing-data mutation. |

Active optional Actions secrets are `FIREWORKS_API_KEY` and `GOOGLE_CLOUD_BILLING_API_KEY`. Together keeps free document collection with comparisons paused; no Together key or deposit is used. Missing active-source keys use explicit official-document fallbacks; no paid database, R2 bucket or Archive.org credential is required. Configure repository notification preferences to receive failed-run alerts.

**Automatic failure tickets (no AI):** `failure-issues.yml` opens an owner-assigned `ci-failure` issue for failed default-branch CI and scheduled/manual collection runs. Tickets contain exact run/commit/job links, bounded redacted evidence, deterministic troubleshooting guidance, verification criteria, and a local coding-agent handoff. Failed reruns update the same ticket; PR/fork runs, cancellations and the reporter itself are excluded. No worker, model subscription, API key, automatic code changes, merge or deployment is involved. Set `ENABLE_FAILURE_ISSUES=false` to disable; it is otherwise on. See [ticket scope, privacy and local-agent usage](docs/ci-failure-tickets.md).

**Optional self-healing (still disabled):** The separate `self-heal.yml` implementation can turn a failed daily parser check into a narrow repair PR, secret-free CI, independent read-only AI review, guarded merge and replacement collection. It currently requires a dedicated paid `OPENAI_API_KEY`/billing configuration; ChatGPT Plus does not fund that API path. The selected operating mode is **failure tickets plus a manually launched local coding agent**, not paid recovery or a private worker. Keep `ENABLE_SELF_HEALING=false`. See [legacy activation, guardrails and residual risks](docs/self-healing.md).

For another installation, create/push a repository deliberately:

```bash
git add .
git commit -m "Build TokenTokenToken pricing dashboard"
gh repo create token3 --public --source=. --remote=origin --push
gh workflow run collect.yml --ref main
gh run list --limit 5
```

Workflows expect the default branch to be `main`. The collection workflow commits using `GITHUB_TOKEN`; no PAT is baked into the project. Protected branches may require allowing the bot to push or switching to reviewed data PRs. Scheduled Actions are best-effort and may be delayed or disabled after prolonged repository inactivity; dispatch manually if needed.

**Publishing separates `main` `deploy.yml` dispatches from automatic data updates.** Actions-based Pages is at **https://yogenpro.github.io/token3/** with `ENABLE_PAGES=true` and `ENABLE_COLLECTION_PUBLISH=true`. On December 30, 2026, the user established standing release authorization for `main` `deploy.yml` dispatches: once changes are merged to `main` (and after strict `collect.yml` verification where collector/policy changes are involved), dispatching `gh workflow run deploy.yml --repo yogenpro/token3 --ref main` no longer requires separate per-release manual authorization. Automatic post-collection publication remains strictly data-only relative to the last successful Pages code baseline: missing baselines, superseded snapshots, unpublished non-data changes and partial/failed collections never auto-publish. Both paths stay main-only, pin the exact dispatch/pushed SHA, and run Python/TypeScript/documentation tests, a production build and browser/accessibility checks before uploading the static allowlist; no collector credentials or inference calls enter publishing. Pushing a branch or opening a PR alone never deploys. See [release policy and race boundaries](docs/publishing.md). GitHub-token data commits do not trigger ordinary push CI workflows, so collector tests run within every collection job.

The public Pages site may be public even for a private repository depending on your GitHub plan. Check visibility before publishing.

## Documentation and maintenance

**Documentation is part of the change, not a follow-up task.** [AGENTS.md](AGENTS.md) records the project guardrails. Agents and contributors must assess this README on every task and update affected scope, views, architecture, source coverage, commands, credential boundaries, workflow gates and limitations **in the same commit/PR** as a behavior or setup change. Update the relevant detailed guide too. If no README change is needed, explain why in the PR; the [PR checklist](.github/pull_request_template.md) and generated failure tickets include that requirement.

The reviewed baseline and collected-provider count above describe the checked-in data, including retained inactive offers. Native record/listing totals, active coverage, prices and health change through legitimate collection; read those from the data/UI rather than treating an undated README number as live inventory. Update declared baseline counts when the retained reviewed catalog or collection scope changes. Do not rewrite history/data just to make documentation tests pass.

`tests/test_documentation.py` runs through the existing Python CI/preflight suite and catches broken local links, nonexistent npm commands, stale declared baseline/scope counts and missing workflow-gate documentation. These mechanical checks cannot prove that every prose description matches behavior; agent instructions and PR review still require that semantic check. Do not weaken the checks to conceal documentation drift.

Detailed guides:

- [Publishing, freshness metadata and post-collection activation](docs/publishing.md)
- [Dashboard views, data layers, projections and change semantics](docs/dashboard-data-organization.md)
- [Collection schema, provenance, history and retention](docs/data-collection.md)
- [Expanded provider scopes and known limitations](docs/collection-expansion.md)
- [Reviewed pricing sources and API capabilities](docs/pricing-sources.md)
- [Recent-model review, evidence and explicit source bindings](docs/reviewed-model-review.md)
- [No-AI failure tickets and local-agent usage](docs/ci-failure-tickets.md)
- [Legacy disabled recovery guardrails and residual risks](docs/self-healing.md)
- [Original MVP plan (historical)](docs/mvp-plan.md)
