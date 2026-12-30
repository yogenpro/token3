# Pricing source/API capability review

Collection should prefer official structured rate catalogs. A model-list API that only returns IDs/capabilities is not a pricing API, and a usage/cost API reports incurred account charges rather than current public list rates. A gateway quote is labeled as that gateway's billing price, never substituted for an originating provider's direct quote. Native discovery remains separate from explicit reviewed source bindings.

## Original quote sources and Vercel

| Provider | Structured pricing source | Current strategy | Credentials |
| --- | --- | --- | --- |
| DeepInfra | `GET https://api.deepinfra.com/models/list`, including original pricing objects | Already API-based, complete returned catalog retained | None |
| Novita | `GET https://api.novita.ai/v3/openai/models`, including decimal prices and units | Already API-based, complete returned catalog retained | None for this public listing |
| Together AI | Retained `GET https://api.together.ai/v1/models` adapter with `pricing` objects | **Comparisons paused**; free serverless document inventory only, no deposit-gated API call | None in current mode; API resumption requires separate review |
| Fireworks | `GET https://api.fireworks.ai/v1/serverless/models`, with per-mode `pricing` SKUs | API-first, complete pagination, no use-case filter; official pricing Markdown fallback | `FIREWORKS_API_KEY` |
| Groq | Documented `/openai/v1/models` schema has IDs/metadata, no list prices | Official `/docs/models.md`; HTML no longer needed for normal collection | No key for pricing document |
| OpenAI API | Documented `/models` response has model metadata, no list prices | Official Standard `.md` tables; validated legacy, split-retention and compact layouts. Current labelled writes use the explicitly reviewed 30m scope; 12h stays native-only | No key for pricing document |
| Anthropic API | Documented `/v1/models` response has capabilities/token limits, no list prices | Official pricing `.md` tables | No key for pricing document |
| Google Gemini API | Documented `models.list`/`Model` resource has capabilities/token limits, no list prices | Official Gemini Developer API pricing `.md.txt`, including inert Markdoc table/tab presentation | No key for pricing document |
| Google Vertex AI | Cloud Billing Catalog API `v1/services` and `v1/services/{id}/skus` | Complete USD SKU inventory with a key, plus pricing document for existing reviewed dashboard quotes; document-only fallback | `GOOGLE_CLOUD_BILLING_API_KEY` |
| Amazon Bedrock | Public AWS Price List bulk JSON catalogs | Already structured feeds (`AmazonBedrock` and `AmazonBedrockFoundationModels`, `us-east-1`) | None |
| Microsoft Foundry (Azure) | Azure Retail Prices API, `serviceName eq 'Foundry Models'` | Complete East US public USD service meters, including Azure OpenAI and other model families; reviewed OpenAI dashboard mappings stay separate | None |
| Vercel AI Gateway | Public `GET https://ai-gateway.vercel.sh/v1/models` | Complete native catalog plus separately curated language-model token quotes with exact source IDs, prompt bands and Standard/Flex/Priority prices; no supplier-route inference | None |

This is an API capability review, not a claim of exhaustive commercial coverage. The providers, source scopes and original units remain explicit. Authenticated listings may be account-scoped. Region scopes for existing Azure/AWS collection are unchanged.

## Source-native expansion and separate quote review

The 15 additional source groups use selected public pricing catalogs/documents with no new credentials: OpenRouter, Vercel AI Gateway, Alibaba Cloud Model Studio, Hugging Face Inference, Snowflake Cortex, Cloudflare Workers AI, Databricks, Oracle Cloud Generative AI, Nebius Token Factory, xAI, Z.ai, OVHcloud, Scaleway, MiniMax and DeepSeek. All enrich the native warehouse; selected scopes across all fifteen now have separately curated quote adapters. The [2026-10-26 review](provider-comparison-expansion.md) documents exact bindings and isolated USD/EUR/DBU/AI Credit bases. Native records still never enter comparisons directly. See [all source URLs, native units, scope boundaries and operational caveats](collection-expansion.md). Google Gemini Developer API and Vertex AI remain separate pricing sources.

The [2026-10-11 recent-model review](reviewed-model-review.md) added 33 identities while preserving the original coverage. Source permission is explicit in `catalog/aliases.yaml`; a model alias present globally is not a price binding for every source. Newer AWS/Vertex/Foundry meters and unsupported source variants remain native-only.

## API details and limits

### November 13 collection investigation (issue #35)

The [failed collection](https://github.com/yogenpro/token3/actions/runs/43444120572/attempts/1)
has two reproduced layout regressions. Kimi's public HTML now serializes K2
model labels as plain string literals instead of guide links. Both inert forms
are accepted without evaluating JavaScript; the same complete tables, exact IDs,
USD/MTok amounts, cache TTL columns and capacity/access conditions remain required.
OVHcloud's website cards now put `€` before the amount. Prefix and suffix EUR
forms retain the same reviewed rates and explicit input/output Mtoken basis;
the separate API catalog still has unknown currency. Bounded public fixture
excerpts retain independent parent-response and excerpt hashes in
`tests/fixtures/issue-35/manifest.json`.

Two other failures required a separate operator decision after the parser repair. Arcee's
[pricing document](https://docs.arcee.ai/get-started/pricing.md), fetched during
this investigation, omits the tracked `deepseek/deepseek-v4-pro-0813` and
`zai-org/glm-5.2` rows. This document alone does not authorize retirement, ID
substitution or dropping arbitrary tracked-binding requirements. Castform's
configured [public pricing host](https://api.castform.com/v1/pricing) fails DNS
resolution during the live dry-run. No replacement endpoint is inferred.
The user subsequently authorized the following bounded policy in
`config/provider_policies.json` on November 13:

- Exclude only those two exact Arcee served IDs from current quote collection,
  completeness requirements and comparisons. The remaining three reviewed IDs
  must all remain present and valid. Native evidence, original quote identities,
  prices, history and availability flags remain intact. Possible retirement is
  unconfirmed; reappearance does not automatically resume excluded quotes.
- Find a verified replacement Castform token-pricing source, or stop collection
  if none can be found. Live requests to its [pricing page](https://www.castform.com/pricing/),
  [current docs](https://castform.com/docs/) and [documentation index](https://castform.com/llms.txt)
  now describe GPU-hour compute. Older search-engine pricing excerpts are stale,
  not a live replacement token feed. Bounded research found no verified replacement,
  so Castform collection is disabled and current comparisons are paused. No new
  GPU collector, hourly-to-token conversion or inferred endpoint is introduced.

There are 46 enabled collectors and 47 retained source groups. Default collection
skips Castform before submitting network work; an explicitly selected Castform
run reports the policy skip, writes nothing and creates no successful observation
or check. Old health/errors remain historical evidence, with collection shown
as stopped in the dashboard. Arcee's three remaining quotes pass a live strict
dry-run under the bounded exclusion. Other source failures still fail strictly.
Resumption requires separate source review. Bounded live Castform evidence and
parent/excerpt hashes are in `tests/fixtures/source-operating-policy/manifest.json`.

The retained-coverage frontend test also distinguishes historical review from
current availability: Liquid's `liquid/lfm-2.5-2.6b` OpenRouter offer is retained
but inactive in the current data. Tests require retained identities and usable
last-good prices, and independently assert that inactive offers cannot enter
current rankings. No production availability or price is changed to satisfy tests.
The real-data history browser test likewise navigates observation-batch pages
when newer collections move its largest historical batch beyond the first page.
It still requires zero event-chunk downloads before selection and exactly the
intersecting chunks afterward, with unchanged event-count and accessibility checks.

### November 14 Vercel source conflict (issue #38)

The [failed collection](https://github.com/yogenpro/token3/actions/runs/43600158518/attempts/1)
includes the unresolved Arcee/Castform failures covered by the November 13
policy above, plus a new missing Vercel binding. A strict Vercel dry-run against
current main reproduced the missing exact `nvidia/nemotron-3-nano-30b-a3b` ID
in the [public pricing API](https://ai-gateway.vercel.sh/v1/models). The
[official model page](https://vercel.com/ai-gateway/models/nemotron-3-nano-30b-a3b)
still advertises that ID and prices. This conflict does not prove retirement,
rename the model or authorize substituting another tariff or source.

On November 14 the user approved excluding only that exact Vercel ID from
current quote collection, tracked-binding completeness requirements and
comparisons in `config/provider_policies.json`. All other Vercel bindings remain
required and valid; pricing, currency, bands and other scope checks still fail
closed. Vercel is not made an authoritative absence-based retirement source.
Original quote identities, aliases, prices, native evidence, history and
availability flags remain retained. Other billing sources' Nano quotes are
unaffected. An excluded ID's reappearance remains native-only until separate
source review authorizes resumption. No existing failed check is rewritten;
new successful health requires an actual collector run under the approved scope.

Bounded public fixture fields and the conflicting model-page excerpt retain
separate response/excerpt hashes and byte counts in
`tests/fixtures/issue-38/manifest.json`. They are regression evidence, not
production observations, recovered historical prices or a full API archive.

### November 19 collection investigation (issue #46)

The [failed attempt](https://github.com/yogenpro/token3/actions/runs/44558195094/attempts/1)
exposed two presentation changes. Alibaba reworded the Singapore pricing
document; the revised headings and rows preserve the 17 reviewed USD quotes,
including the exact prompt bands, thinking columns and Qwen3.7 Plus discount.
Snowflake added Cortex Sense to the caption of the shared Table 6(b) in its
November 17 PDF. The revised caption still explicitly includes Cortex Inference
with Prompt Caching. Each page must identify the same AI Credit unit and billing
columns. The three reviewed model rows and their Preview terms are unchanged.
Bounded public regression excerpts and provenance are in
[`tests/fixtures/issue-46`](../tests/fixtures/issue-46).

OVHcloud's default English page returned dollar cards. On November 19 the user
approved the [Ireland catalog](https://www.ovhcloud.com/en-ie/public-cloud/ai-endpoints/catalog/)
for the two reviewed GPT-OSS quotes, as proposed in
[PR #44](https://github.com/yogenpro/token3/pull/44). The Ireland page explicitly
publishes the same EUR amounts per million input/output tokens. The native API
catalog still has unverified currency. Legacy EUR captures remain readable.

Vercel's public API omitted `inception/mercury-2`, `inception/mercury-2.5` and
`minimax/minimax-m2`. The same three IDs returned HTTP 404 from the documented
[per-model routes](https://vercel.com/docs/ai-gateway/sdks-and-apis/rest-api#get-model-endpoints),
while their public model pages still advertise pricing. The user approved
excluding these exact IDs from current reviewed quotes, completeness requirements
and comparisons on November 19. This incorporates the Mercury proposal from
[PR #42](https://github.com/yogenpro/token3/pull/42) and the MiniMax M2 finding
from issue #46. All other Vercel bindings remain required. The exclusions preserve
retained observations and availability flags. Reappearance requires separate
source review. Vendor retirement remains unconfirmed.

### November 24 collection investigation (issue #59)

The [failed run](https://github.com/yogenpro/token3/actions/runs/45451893963/attempts/1)
reported failures for Alibaba, Mistral, Upstage and xAI. A strict dry-run on
current main reproduced all four.

- [Alibaba Model Studio](https://docs.modelstudio.console.alibabacloud.com/en/model-studio/model-pricing.md)
  now uses English paths in the reworded Singapore Qwen cache and Batch links.
  The parser accepts each exact locale form. All 17 reviewed quotes preserve
  prices, served IDs, prompt bands, mode, discount and regional scope.
- [Mistral API pricing](https://docs.mistral.ai/inference/pricing) serves HTML,
  and the former Markdown route returned HTTP 404. The parser checks the exact
  API IDs and per-million-token components in the inert serialized table data
  against the rendered USD/Standard controls and rates. All six reviewed
  quotes and their unknown cache fields match the preceding source.
- [Upstage's compatibility notice](https://console.upstage.ai/docs/capabilities/generate/chat)
  confirms that both previously reviewed IDs still work under their current
  hyphenated version names. The [Pro 4](https://console.upstage.ai/docs/models/solar-pro-4)
  and [Mini 4](https://console.upstage.ai/docs/models/solar-mini-4) documents
  distinguish list prices from promotions, also reflected in the
  [API pricing cards](https://www.upstage.ai/pricing/api). The user approved
  quarantining only the two existing Solar 4 quotes. Collection retains the
  original USD list amounts per million input, output and cached tokens under
  the same offering IDs and marks their scope unverified. Promotional schedules
  and Contributor rates remain native evidence. Workload estimates and
  cheapest-price results exclude the quarantined quotes until separate review.
- The [xAI public pricing table](https://docs.x.ai/developers/pricing) omits
  `grok-build-0.1`. The user approved excluding this exact xAI binding on
  November 20. Both retained price bands, original observations, native evidence
  and availability flags are preserved. The remaining four models still require
  both bands. Retirement is unconfirmed, and reappearance requires a separate
  source review.

### November 25 collection investigation (issues #61 and #62)

[Issue #61’s failed run](https://github.com/yogenpro/token3/actions/runs/45487201555/attempts/1)
and the [November 25 scheduled run](https://github.com/yogenpro/token3/actions/runs/45662484980/attempts/1)
omitted the five reviewed Novita routes in the [Hugging Face router catalog](https://router.huggingface.co/v1/models).
Later public per-model route mappings also omitted them. The
[provider guide](https://huggingface.co/docs/inference-providers/providers)
still lists Novita, so retirement is unconfirmed. Hugging Face’s
[billing guide](https://huggingface.co/docs/inference-providers/pricing)
describes charges and credits for routed use. The separately reviewed direct rates
use [Novita’s own public model API](https://api.novita.ai/v3/openai/models), with a
[public pricing page](https://novita.ai/pricing) for reference. A live strict dry-run
confirmed independent Novita API quotes for all five reviewed models.

The user approved pausing these exact Hugging Face source bindings on November 25.
The approval covers `Qwen/Qwen3.8-27B`, `deepseek-ai/DeepSeek-V4-Pro-0813`,
`openai/gpt-oss-120b`, `zai-org/GLM-5.3` and `zai-org/GLM-5.3-Flash`.
They stay out of estimates, rankings, workload maps and comparison CSVs. The
validated public native router catalog and billing guide continue to refresh.
Original quote IDs, observations, native history and availability flags are
retained. A returning route requires separate review before resumption.

[Issue #62](https://github.com/yogenpro/token3/issues/62) also reported a
[Mistral API pricing](https://docs.mistral.ai/inference/pricing) presentation
change. Its rendered model links now use a single slash before `models/`.
The collector accepts that exact path and the prior double-slash form, requiring
one matching rendered row with the same rates as the serialized model data.
All six reviewed Standard USD quotes preserve their exact IDs, amounts, token
units and cache-price unknowns. The controls and duplicate-row checks remain in
effect.

### December 1 collection investigation (issues #69 and #70)

The [November 30 run](https://github.com/yogenpro/token3/actions/runs/46492679306/attempts/1)
and the [December 1 Pacific time run](https://github.com/yogenpro/token3/actions/runs/46795390263/attempts/1)
retained their last good reviewed observations when strict collection failed.
An operator approved these exact current quote exclusions on December 1:

| Billing source | Exact reviewed source ID | Official evidence |
| --- | --- | --- |
| Anthropic direct | `Claude Sonnet 4.5` | The direct Claude API retired `claude-sonnet-4-5-20250929` on November 30. Other billing sources have independent lifecycle and pricing evidence. [Anthropic model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations) |
| Gemini Developer API | `gemini-2.5-pro`, `gemini-2.5-flash` | From December 1, Google routes these requests to Gemini 3.8 Flash and Gemini 3.5 Flash-Lite respectively at their own rates. Gemini 2.5 Flash-Lite has a separate binding. [Google Gemini release notes](https://aistudio.google.com/docs/changelog#12-01-2026) |
| Mistral API | `codestral-2508` | Mistral's current pricing table removed Codestral 25.08. Mistral deprecated it on November 30 and lists retirement for December 31. [Mistral pricing](https://docs.mistral.ai/inference/pricing), [Mistral model lifecycle dates](https://docs.mistral.ai/models) |

The four exclusions apply to current quote collection, completeness and
comparisons. Original IDs, prices, history, native evidence and availability
flags remain retained. All other reviewed bindings remain required. Mistral
continues to verify the active USD/Standard controls and rendered/serialized rate
agreement for its five reviewed Generalist models. The empty Code table stops
being a completeness requirement because its sole reviewed binding is excluded.

The [Alibaba Singapore price table](https://docs.modelstudio.console.alibabacloud.com/en/model-studio/model-pricing.md)
now places Qwen 3.5 Flash in an explicit shared thinking/non-thinking column.
The collector accepts that observed alignment with the same paid USD amounts,
region, output basis, and prompt band. It still validates all 17 reviewed quotes.

The [Upstage chat guide](https://console.upstage.ai/docs/capabilities/generate/chat)
continues to witness the legacy Solar Pro 4 snapshot. The
[official version history](https://console.upstage.ai/docs/models/history#solar-mini-4-260922)
separately witnesses the exact legacy Solar Mini 4 snapshot `solar-mini4-260922`.
The unpinned Mini aliases switch to Solar Mini 4.5 on December 3 KST. The
collector requires the original version evidence and fails closed for the
pinned Mini quote from December 30 KST, the announced sunset date. Both quotes
retain their prior USD list-rate scope and remain excluded from estimates and
winners under the existing quarantine.

The [Nebius public catalog](https://tokenfactory.nebius.com/api/public/models_info)
reported `error` for the reviewed `deepseek-ai/DeepSeek-V4-Pro-0813` flavor.
The operator chose to keep this exact binding required. That response retains
last-good reviewed prices and fails strict collection, with separately
validated native evidence where available.

### December 4 collection investigation (issue #74)

The former MiniMax pay-as-you-go URL redirects to the [international pricing
overview](https://platform.minimax.io/docs/pricing/overview.md#models/text).
MiniMax placed the M3 Standard and Priority tables inside its Legacy Models
accordion. The collector reads both nested tabs, preserving all four reviewed
USD-per-million-token quotes, their full-prompt bands, and their published 50%
discount. The native inventory retains the legacy tier labels and captures the
separately listed MiniMax M4 and M3.1 Flash rates as evidence.

The [Upstage chat guide](https://console.upstage.ai/docs/capabilities/generate/chat)
now confirms the legacy Solar Pro 4 IDs separately. The [Solar Mini 4 model
page](https://console.upstage.ai/docs/models/solar-mini-4) lists the dated
`solar-mini-4-260922` heading without the redirected alias, and the [version
history](https://console.upstage.ai/docs/models/history#solar-mini-4-260922)
confirms the exact legacy `solar-mini4-260922` binding and its December 30 KST
sunset. The collector requires both documents for that snapshot and retains
the existing list rates and workload quarantine for both Upstage offers.

### December 14 collection investigation (issues #72 through #92)

Daily collection runs from December 2 through December 13 (including
[run 49167015391, attempt 1](https://github.com/yogenpro/token3/actions/runs/49167015391/attempts/1))
retained all last-good reviewed observations across six failing providers. The
earlier Nebius error ([issue #72](https://github.com/yogenpro/token3/issues/72))
resolved on its own; `deepseek-ai/DeepSeek-V4-Pro-0813` remains required and
live strict dry-run passes all five Nebius quotes.

- **OpenAI API (operator policy approval):** OpenAI's
  [official deprecations guide](https://developers.openai.com/api/docs/deprecations.md)
  and individual model pages (`Status: Shut down`) confirm that six tracked
  models—`gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro`, `o3` and
  `o3-pro`—were shut down on **December 11, 2026** and removed from
  [OpenAI pricing](https://developers.openai.com/api/docs/pricing.md). On
  December 14, the operator approved excluding those exact six direct OpenAI
  bindings in `config/provider_policies.json`. Original identities, quotes,
  history, native evidence and availability flags remain retained, and
  reappearance requires separate source review. All 21 remaining tracked OpenAI
  models (33 offerings) remain required with unchanged rates.
- **Alibaba Cloud Model Studio (layout/wording repair):** The
  [official pricing Markdown](https://docs.modelstudio.console.alibabacloud.com/en/model-studio/model-pricing.md)
  updated English wording (`In billing ranges, K indicates 1,000 and M indicates
  1,000,000.`, `Number of input tokens per request`, `The current capabilities
  are equivalent to`, `enjoys discounts`, `Original $... (limited-time 20%
  discount)`, `No tiered pricing`, and `Mode` on the shared Flash table) and
  added separate `Global` service deployment-scope rows (routing across all
  globally available nodes including the Chinese mainland, per
  [Singapore regional access](https://docs.modelstudio.console.alibabacloud.com/en/model-studio/singapore-regional-access-information.md))
  under the Singapore tab for `qwen3.7-plus` and `qwen3.8-flash`. Reviewed
  quotes stay strictly pinned to `Singapore / International` (excluding Chinese
  mainland) with all 17 amounts, bands and served versions unchanged; `Global`
  rows remain native-only evidence and cannot substitute for missing
  `International` rows.
- **Anthropic API (layout/link repair):** The
  [official pricing Markdown](https://platform.claude.com/docs/en/about-claude/pricing.md)
  changed the limited-availability support link on `Claude Mythos 5` and
  `Claude Mythos 5.1` from `https://support.claude.com/en/articles/14604842` to
  `https://support.claude.com/articles/14604842`. The parser accepts both exact
  URLs, rejects duplicate rows, and preserves all 16 active reviewed quotes.
- **Snowflake Cortex (PDF table layout repair):** Table 6(b) of the
  [Service Consumption Table PDF](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
  split `Cache Write` into three columns: `Cache Write`,
  `Cache Write (5-minute)` and `Cache Write (60-minute)`. The parser validates
  either the legacy four-column header or the consistent six-column header
  across all continuation pages and rejects ambiguous or empty cache-write
  cells. All three reviewed AI Credit quotes (`claude-opus-5-5`, `glm-5.3`,
  `kimi-k3`) keep identical input, output and cache-read rates with
  `cache_write_per_million: null`; `claude-opus-5-5` records both excluded
  cache-write amounts (`2.5` 5-minute and `4.00` 60-minute AI Credits/1M) in
  its provenance note without choosing a retention tier.
- **MiniMax and Upstage:** Both fixes from the December 4 investigation above
  are included and re-verified against live official sources.

### December 16 collection investigation (issues #96 through #99)

The [December 16 02:19 UTC run](https://github.com/yogenpro/token3/actions/runs/49700496151/attempts/1)
(issues #96 and #97) and the [December 16 17:14 UTC run](https://github.com/yogenpro/token3/actions/runs/49856389407/attempts/1)
(issues #98 and #99) retained all last-good reviewed observations across five
failing providers while preserving valid native evidence.

- **Google Gemini API (layout repair + operator policy approval):** Google's
  [official pricing Markdown](https://ai.google.dev/gemini-api/docs/pricing.md.txt)
  switched from Markdoc tables/tabs to `{#slug}` heading anchors, plain tier
  labels (`Standard`, `Batch`, `Flex`, `Priority`) and flat HTML `<table>`
  blocks. `providers/markdoc.py` converts these embedded HTML tables back into
  strict pipe tables (failing closed on nested tables, merged cells or pipes in
  cells) and restores heading/tier scopes for both reviewed quotes and native
  inventory (`scripts/catalog_inventory.py`). Separately, Google's
  [deprecations guide](https://ai.google.dev/gemini-api/docs/deprecations.md.txt)
  and [Gemini 4 Argon model page](https://ai.google.dev/gemini-api/docs/models/gemini-4-argon.md.txt)
  confirm that `gemini-4-argon` is deprecated, removed from pricing, blocked for
  new projects, and automatically routed to `gemini-4-carbon` at Carbon rates
  for existing projects effective **December 15, 2026**. On December 16, the
  operator approved adding exact `gemini-4-argon` to `config/provider_policies.json`
  alongside `gemini-2.5-pro` and `gemini-2.5-flash`. Original quotes,
  identities, history, native evidence and availability flags stay retained; all
  six remaining tracked Gemini Developer API models (11 offerings) remain
  required with unchanged rates.
- **OpenAI API (wording repair):** The
  [official pricing Markdown](https://developers.openai.com/api/docs/pricing.md)
  reworded its 272K boundary notice before `### Standard pricing data` from
  `Short context: ≤272K input tokens. Long context: >272K input tokens.` to
  `Use **Short** for up to 272,000 input tokens. Above that, use **Long** where available.`
  Official model pages confirm the same 272,000-input-token boundary and
  full-request Long billing rule for tracked long-context models. The parser
  accepts either exact statement (requiring the updated wording in the Standard
  preamble/section, not later tiers) and preserves all 33 active OpenAI quotes.
- **Meta Model API (table-layout repair):** Meta removed Contributor mode from
  Model API on **December 16, 2026** (retaining it only for Muse Code
  subscriptions), dropping the `Contributor mode (per 1M tokens)` column from
  the `Muse Wonder` and `Muse Spark` tables in
  [Meta pricing](https://dev.meta.ai/docs/pricing-rate-limits.md) and updating
  the long-context note to
  `No long-context premium on Muse Wonder, Muse Spark, and Muse Ember 1.1`
  alongside unreviewed `Muse Ember 1.0`'s >200K tiers. The parser accepts either
  the legacy three-column layout or the current two-column Standard-mode table,
  verifies the Muse Wonder/Muse Spark no-long-context-premium guarantee, keeps
  Muse Ember native-only, and preserves all four Standard-mode quotes unchanged.
- **Upstage (list-price link repair):** The
  [Solar Pro 4 model document](https://console.upstage.ai/docs/models/solar-pro-4.md)
  replaced `A promotional discount is currently applied.` in `## List price`
  with `For any active promotional discounts, see [Pricing](https://www.upstage.ai/pricing/api?utm_medium=console&utm_source=docs-models&utm_content=text-link).`
  Both the document summary rates (`$0.15/$0.60/$0.03`) and the API pricing page
  confirm the same active 50% discount against unchanged `$0.30/$1.20/$0.06` USD
  list rates. The parser accepts that exact Upstage pricing link while rejecting
  unexpected URLs, prose, or summary rates exceeding list rates; both Solar 4
  quotes remain quarantined (`pricing_scope_unverified: true`) under the
  November 24 decision.
- **Snowflake Cortex (PDF footnote removal + operator-approved availability witness):**
  The **December 16, 2026**
  [Service Consumption Table PDF](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
  removed superscript `5` Preview markers from all Table 6 model rows while
  keeping identical six-column Table 6(b) AI Credit rates for `claude-opus-5-5`
  (`2.00`/`10.00`/`0.10`), `glm-5.3` (`0.84`/`2.64`/`0.156`) and `kimi-k3`
  (`1.50`/`7.50`/`0.15`) plus page 26's general Previews clause. Because Table
  6(b) no longer distinguishes GA from Preview per row, the operator approved
  fetching and validating Snowflake's official
  [Model availability for Snowflake Cortex AI](https://docs.snowflake.com/en/user-guide/snowflake-cortex/model-availability.md)
  (`Product availability` -> `Cortex Inference` column) whenever tracked Table
  6(b) rows omit superscript `5`. That witness confirms `claude-opus-5-5` is
  now **GA** (`variant: "standard"`) while `glm-5.3` and `kimi-k3` remain
  **Public Preview** (`variant: "preview"`, subject to Snowflake Preview Terms).
  All three offerings retain their exact existing offering IDs and AI Credit
  amounts; legacy superscript-`5` PDFs continue to parse without fetching the
  availability witness, and missing/ambiguous/private-preview/legacy stages fail
  closed. The availability document is hashed in the capture and recorded in
  `source_urls` while remaining outside native pricing records.

### December 22 collection investigation (issues #106 through #111)

The [December 20 run](https://github.com/yogenpro/token3/actions/runs/50623888449/attempts/1)
(issues #106 and #107), [December 21 run](https://github.com/yogenpro/token3/actions/runs/50832712725/attempts/1)
(issues #108 and #109) and [December 22 run](https://github.com/yogenpro/token3/actions/runs/51076089512/attempts/1)
(issues #110 and #111) retained all last-good reviewed observations across
Vercel AI Gateway and Moonshot AI while preserving valid native evidence.

- **Moonshot AI (K3 table row-count repair):** The
  [Kimi chat pricing page](https://platform.kimi.ai/docs/pricing/chat) added a
  fourth K3 series row (`kimi-k3.2-flash` at `$0.30` input, `$1.20` output,
  `$0.006` cached input, `$0.30` 5-minute cache write and `$0.60` 1-hour cache
  write per MTok) alongside `kimi-k3.1-pro`, `kimi-k3.1-pro-highspeed` and
  `kimi-k3`. `providers/moonshot.py` previously required exactly three rows per
  serialized table. It now accepts serialized K3/K2 tables with three or more
  unique model IDs while still failing closed on truncated tables (`<3` rows),
  duplicate IDs within or across tables, reviewed models moving between the K3
  and K2 series tables, unsupported row syntax, changed headers/units, or
  altered capacity/K2-retirement prose. All three reviewed quotes (`kimi-k3`,
  `kimi-k2.7-code`, `kimi-k2.6`) preserve identical rates, context windows and
  scope; `kimi-k3.2-flash` is captured as native-only
  (`comparison_eligible: false`).
- **Vercel AI Gateway (operator policy approval):** Vercel's
  [public pricing API](https://ai-gateway.vercel.sh/v1/models) (570 models)
  omitted exact `minimax/minimax-m2.7`, and its documented
  [per-model endpoints route](https://vercel.com/docs/ai-gateway/sdks-and-apis/rest-api#get-model-endpoints)
  (`https://ai-gateway.vercel.sh/v1/models/minimax/minimax-m2.7/endpoints`)
  returned HTTP 404 (`model_not_found`), while its
  [public model page](https://vercel.com/ai-gateway/models/minimax/minimax-m2.7)
  continued advertising `minimax/minimax-m2.7` pricing. On December 22, the
  operator approved adding exact `minimax/minimax-m2.7` to
  `config/provider_policies.json` alongside the four prior Vercel exclusions
  (`nvidia/nemotron-3-nano-30b-a3b`, `inception/mercury-2`,
  `inception/mercury-2.5` and `minimax/minimax-m2`). All 40 remaining tracked
  Vercel models (70 active offerings) stay required and parse cleanly;
  OpenRouter continues tracking `minimax/minimax-m2.7` independently. Original
  identities, quotes, native evidence, history and availability flags stay
  retained; vendor retirement remains unconfirmed, and reappearance requires
  separate source review. Bounded public regression excerpts and separate
  parent/excerpt hashes are in
  [`tests/fixtures/issues-106-111/manifest.json`](../tests/fixtures/issues-106-111/manifest.json).

### December 23 collection investigation (issues #113 through #115)

The [December 23 scheduled run](https://github.com/yogenpro/token3/actions/runs/51347956607/attempts/1)
(issues #113 and #114) and the post-merge
[December 23 dispatched run](https://github.com/yogenpro/token3/actions/runs/51361018933/attempts/1)
(issue #115, which confirmed Moonshot AI and Vercel AI Gateway healthy) surfaced
a layout regression in Perplexity's
[Agent API Models document](https://docs.perplexity.ai/docs/agent-api/models.md)
while preserving all five last-good Perplexity quotes and valid native evidence.

- **Perplexity API (section-scope repair):** Perplexity added a separate
  `## Reasoning effort` section containing a two-column HTTP-400 validation
  table (`Model`, `Values that return HTTP 400`) that lists
  `perplexity/deepseek-v4-pro-0813`. Because `providers/coverage_quotes.py`
  previously scanned every Markdown table in the entire document, that
  non-pricing table tripped the pricing-header guard. All five reviewed
  Perplexity Agent API quotes (`perplexity/glm-5.3`, `perplexity/glm-5.3-flash`,
  `perplexity/deepseek-v4-pro-0813`, `perplexity/kimi-k3` and
  `perplexity/sonar`) remain unchanged inside `## Available Models` with exact
  USD/1M rates, `—` service-tier cells and the `"currency": "USD"` witness. The
  parser now requires a single `## Available Models` section and restricts
  reviewed-table scanning to that section while still failing closed on any
  altered headers, conditional rates, non-default service tiers, duplicate rows
  or unexpected tables inside `## Available Models`. Native inventory continues
  capturing the complete document (including `## Reasoning effort` and
  unreviewed models) as `comparison_eligible: false`. Bounded public regression
  evidence and SHA-256 provenance are in
  [`tests/fixtures/issues-113-115/manifest.json`](../tests/fixtures/issues-113-115/manifest.json).

### December 30 collection investigation (issues #117 through #128)

Daily collection runs from December 24 through December 29
([51598755932](https://github.com/yogenpro/token3/actions/runs/51598755932/attempts/1),
[51794573800](https://github.com/yogenpro/token3/actions/runs/51794573800/attempts/1),
[51951516181](https://github.com/yogenpro/token3/actions/runs/51951516181/attempts/1),
[52114171659](https://github.com/yogenpro/token3/actions/runs/52114171659/attempts/1),
[52338896156](https://github.com/yogenpro/token3/actions/runs/52338896156/attempts/1)
and
[52547181206](https://github.com/yogenpro/token3/actions/runs/52547181206/attempts/1))
retained all last-good reviewed observations across Vercel AI Gateway and
Upstage while preserving valid native evidence (Perplexity recovered after the
December 23 repair and succeeded in the December 28 and 29 runs).

- **Vercel AI Gateway (native router repair + operator policy approval):**
  Vercel's [public pricing API](https://ai-gateway.vercel.sh/v1/models) (574
  models) added the `vercel/auto` meta-router (`"kind": "router"`, routing to
  `google/gemini-4-neon`, `openai/gpt-6.2-sol` and `google/gemini-helium`),
  which omits the `pricing` object; its
  [official model page](https://vercel.com/ai-gateway/models/vercel/auto)
  explains that callers pay for the answering member model and any decision
  call. `scripts/extended_inventory.py` previously required an object `pricing`
  field on every gateway row. It now accepts omitted `pricing` strictly for
  Vercel `kind: "router"` rows that publish a nonempty string `models` list,
  normalizing them as unpriced native-only records (`rates: []`,
  `billing.rules: null`, `billing.currency: null`,
  `billing.state: "source_native_or_unpriced"`, `comparison_eligible: false`,
  preserving `metadata.kind` and `metadata.models`) while continuing to fail
  closed on missing or malformed `pricing` for non-router rows, OpenRouter rows,
  or reviewed quotes (`providers/reviewed_inventory.py`). Separately, the same
  574-model API listing and documented
  [per-model endpoints route](https://vercel.com/docs/ai-gateway/sdks-and-apis/rest-api#get-model-endpoints)
  omitted `inception/mercury-3` and `moonshotai/kimi-k2.7-code` (both returning
  HTTP 404 `model_not_found`): `moonshotai/kimi-k2.7-code`'s
  [Vercel model page](https://vercel.com/ai-gateway/models/moonshotai/kimi-k2.7-code)
  still advertises pricing (while DeepInfra and Moonshot AI direct track it
  independently), whereas `inception/mercury-3`'s Vercel model page returns
  HTTP 404 and no `inception/*` entries remain in Vercel's API while
  [Inception Labs' official models page](https://docs.inceptionlabs.ai/get-started/models)
  still lists Mercury 3 directly. On December 30, the operator approved adding
  exact `inception/mercury-3` and `moonshotai/kimi-k2.7-code` to
  `config/provider_policies.json` alongside the five prior Vercel exclusions.
  All 38 remaining tracked Vercel models (68 active offerings) stay required and
  parse cleanly. Original identities, quotes, native evidence, history and
  availability flags stay retained; vendor retirement remains unconfirmed, and
  reappearance requires separate source review.
- **Upstage (December 30 KST sunset operator policy approval):** On
  December 29 `15:01 UTC` (December 30 `00:01 KST`), Upstage's collector tripped
  its planned `UPSTAGE_MINI_SUNSET` fail-closed guard for `solar-mini4-260922`.
  Upstage's [model directory](https://console.upstage.ai/docs/models.md) now
  lists `Solar Pro 4` and `Solar Mini 4.5` without `Solar Mini 4`, and its
  [version history](https://console.upstage.ai/docs/models/history.md) and
  [Solar Mini 4 model page](https://console.upstage.ai/docs/models/solar-mini-4.md)
  state that `solar-mini-4-260922` (including legacy name `solar-mini4-260922`)
  is fully deprecated on **December 30, 2026 (KST)** with requests returning an
  error after that date while unpinned aliases route to the separate
  `solar-mini-4-5` model. On December 30, the operator approved adding exact
  `solar-mini4-260922` to `config/provider_policies.json`. Original identity,
  quote, history, native evidence and availability flags remain retained;
  `solar-pro4-260806` remains required and quarantined
  (`pricing_scope_unverified: true`) at its unchanged USD list rates. Resumption
  requires separate source review. Bounded public regression excerpts and
  SHA-256 provenance are in
  [`tests/fixtures/issues-117-128/manifest.json`](../tests/fixtures/issues-117-128/manifest.json).

### December 30 Snowflake PDF layout repair (issue #130)

The post-merge [December 30 dispatched run](https://github.com/yogenpro/token3/actions/runs/52697732212/attempts/1)
(issue #130, which verified Vercel AI Gateway and Upstage healthy) surfaced two
layout shifts in Snowflake's **Effective: December 29, 2026**
[Service Consumption Table PDF](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
while retaining Snowflake's three last-good AI Credit quotes and valid native
evidence:

- **Table 6(b) inline-top header layout:** On page 20, `pypdf` layout extraction
  places `Model`, `Input`, `Output`, all three `Cache Write` labels and
  `Cache Read` on the first column-header line, with `(5-minute)` and
  `(60-minute)` aligned directly beneath the second and third `Cache Write`
  columns on the next line (continuation page 21 retains the stacked two-line
  wrap). `providers/comparison_expansion.py` now validates either the stacked
  six-column header or the inline-top six-column header with explicit horizontal
  column-alignment checks for `(5-minute)` and `(60-minute)` while continuing to
  reject mixed 4/6-column pages, misaligned or renamed TTL headers, or altered
  credit units.
- **Consecutive-page Previews clause wrap:** Additional rows pushed the general
  Previews clause across the page 26/27 break (`...applies to Previews, provided
  that` at the bottom of page 26, followed by numbered footnotes 29–30 and page
  number `26`, and `Previews may be subject to different pricing...` at the top
  of page 27). The parser now accepts the exact clause split across consecutive
  pages when only numbered bottom-of-page footnotes and the page number appear
  between the two halves.

All three reviewed AI Credit quotes (`claude-opus-5-5` GA/`standard` at
`2.00`/`10.00`/`0.10`, `glm-5.3` Public Preview/`preview` at
`0.84`/`2.64`/`0.156`, `kimi-k3` Public Preview/`preview` at
`1.50`/`7.50`/`0.15`), offering IDs and official `model-availability.md` release
stages remain unchanged (`claude-opus-5-5` formats its excluded 5-minute cache
write as `2.50` rather than `2.5`). Bounded public regression excerpts and
SHA-256 provenance are in
[`tests/fixtures/issue-130/manifest.json`](../tests/fixtures/issue-130/manifest.json).

### OpenRouter public catalog availability

The [official Models guide](https://openrouter.ai/docs/guides/overview/models)
states that omitting `offset` and `limit` returns the full list with
`links.next: null`; the default response covers text-output models. The exact
public `https://openrouter.ai/api/v1/models` source is authoritative only for
availability in that gateway catalog. Filtered URLs, individual model lookups,
authenticated catalogs and other providers do not inherit that authority.

Collection requires a nonempty object list, an integer `total_count` equal to its
length, an explicit null next-page link, no unresolved pagination, and unique
nonempty public model IDs. Reviewed rows still require their exact source
bindings, original currency, token basis, supported components and text output.
An invalid remaining quote or a snapshot with no reviewed quotes fails closed;
no offerings are retired from such a snapshot. Reduced legacy regression
fixtures without completeness proof must still contain all tracked bindings.

On a successful complete snapshot, reviewed offers absent from this list become
inactive through the existing collector lifecycle. Their aliases, offering IDs,
last-seen dates, last-good prices and every historical observation are retained.
Reappearance restores the same offering identity. This records OpenRouter listing
availability, not upstream vendor discontinuation or an inferred retirement date.

The November 5, 2026 [failed run](https://github.com/yogenpro/token3/actions/runs/42047163173)
returned 452 distinct IDs with a matching total and null next-page link, omitting
`minimax/minimax-m2` and `minimax/minimax-m2.1`. A live strict dry-run reproduced
the omission; public individual-model lookups returned 404 during investigation.
The bounded regression fixture retains every returned ID and exact quote fields,
with separate parent-source and reduced-fixture hashes. It is test evidence,
not a new production observation or historical import. Source amounts, billing
scope and source bindings are unchanged by this repair.

### OpenAI Standard table and cache-write scope

The [official pricing Markdown](https://developers.openai.com/api/docs/pricing.md) now reorders input/output/cache columns, separates 30-minute and 12-hour writes, and lists GPT-5.4 mini in a compact input/output/cached-input table. The 2026-10-21 failed capture and the 2026-10-22 investigation fetched the same body SHA-256: `129d6019819379a6f30edc0811d4631ddb085dcd4b3b1d0012a945cd1af1bfbf`.

The parser accepts only complete, distinct named columns from the three reviewed layouts. Standard's own preceding/in-section USD-per-million basis is required; a denominator in Batch cannot supply missing Standard evidence. Malformed/duplicate tracked rows, unknown/duplicate headers, missing known long-context prices and changed 272K boundaries fail closed. Exact source IDs, global region, Standard tier and known/unverified capacities remain unchanged; the compact table cannot erase a known long-prompt schedule.

The user explicitly approved **current 30-minute cache-write scope** during issue #3 investigation. All 11 retained quote identities and input/output/cache-read/selected-write amounts match this source interpretation. The equal amounts do **not** prove historical TTL equivalence: original unqualified write observations remain retention-unverified. Current quote notes state 30-minute retention; 12-hour components stay native-only and are never selected as a fallback or because they are cheaper. Cache writes remain excluded from workload estimates. Missing writes stay unknown (`null`), not free. No historical observations, prices or source hashes are rewritten; see [the dated scope review](reviewed-model-review.md).

### Vercel AI Gateway

The [REST reference](https://vercel.com/docs/ai-gateway/sdks-and-apis/rest-api) defines token costs and `[min,max)` ranges (inclusive minimum, exclusive maximum). Reviewed prices convert USD/token to USD/1M and preserve each integer prompt interval. Missing, overlapping, incomplete or conflicting schedules fail closed. [Service tiers](https://vercel.com/docs/ai-gateway/models-and-providers/service-tiers) are best-effort routing requests, not latency or actual-served-tier guarantees.

Only source-bound language identities and explicitly published Standard/Flex/Priority prices are quoted. Fast, ultrafast, regional, Batch and non-token components stay in the full native rules; no supplier endpoint is inferred. Cache-write TTL is unverified, not copied from another provider. Quote parsing can fail while the complete fetched native source is retained and last-good comparison prices remain intact. No inference API is called.

Unreviewed peak schedules or other unsupported billing components quarantine advertised base quotes from estimates, cheapest-price results, workload-map winners and comparable history charts. This check applies both to the model's shared pricing and inside each Flex/Priority tier, including every prompt band of that tier. A condition confined to one tier does not quarantine the other tiers. Native rules, base amounts and observation identities remain intact; no multiplier or applicable period is inferred. The known DeepSeek V4 Pro 0813 gateway scope remains quarantined pending a separate review even if its modifier disappears.

### Microsoft Foundry (Azure)

Microsoft's [Foundry Models overview](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure) states that models sold by Azure include all Azure OpenAI models and selected third-party models. The public [Azure Retail Prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices) exposes their service as `Foundry Models`.

The collector now uses `serviceName eq 'Foundry Models' and armRegionName eq 'eastus'`, replacing the narrower OpenAI product-name filter. Live verification found **1,699 meters**, including all **1,248 prior OpenAI meter IDs** plus **451 additional meters**. Examples include DeepSeek, Llama, Mistral, Phi, Grok, Qwen, Kimi, Cohere, MAI and BFL Flux product families, plus managed-compute and provisioned-capacity products. These are meter counts, not unique model counts, and can change.

- Public USD retail prices, complete pagination, and the existing East US billing scope; no Azure account or key required.
- Native currencies, units, tiers, dates, reservations and service/product metadata remain explicit. Hourly capacity is not converted into token pricing.
- Provider ID `azure` and historical offering IDs remain stable. The dashboard label is **Microsoft Foundry**; reviewed GPT-5.4/mini comparisons remain Azure OpenAI quotes. Other families are not automatically treated as comparable dashboard offerings. Product identity is checked before matching OpenAI version-like SKUs.
- This feed is **not** the entire Foundry marketplace or platform: partner Marketplace offers may have separate pricing, Foundry Tools is a separate service, and managed compute can incur additional infrastructure charges. No negotiated rates or account-specific offers are collected.

### Together

The [List Models API reference](https://docs.together.ai/reference/models) explicitly describes model metadata **including pricing**. Text models expose `pricing.input`, `pricing.output`, and optional `pricing.cached_input`. The [official serverless catalog](https://docs.together.ai/docs/serverless/models) identifies USD-per-million text-token units.

**Current operating decision:** the user declined the API deposit. `config/provider_policies.json` pauses reviewed comparisons while retaining free document inventory. No authenticated request is made even if a local key exists. Old quotes/history and active flags remain retained, not treated as fresh/current comparisons or vendor delistings.

If separately resumed, the retained API adapter fetches the entire response for all model types, then retains its source-native pricing records in the full inventory (not a permanent authenticated raw-response archive). Only reviewed text model IDs enter the existing dashboard. Hourly, base, fine-tuning and non-text fields are not relabeled as text-token prices. Missing cache rates remain unknown. Because authentication can affect visibility, absence in this response does not automatically retire an existing offering.

### DeepSeek official API evidence

The [official pricing page](https://api-docs.deepseek.com/quick_start/pricing) is collected separately from all gateways. Its transposed model table is now validated for completeness and aligned into additional native model records; original rows remain. Six explicit cache-hit/cache-miss/output rates retain peak/off-peak conditions, exact served versions, UTC windows and the Chinese-public-holiday exception. The separate 2026-10-26 review adds explicit peak/off-peak scenario quotes, with exact served versions and schedule validation. It does not infer current applicability or rewrite history. Retrieval now uses the working [canonical trailing-slash URL](https://api-docs.deepseek.com/quick_start/pricing/), preserving the historic native document identity.

Evidence review on **2026-10-18** found Flash input/output rates of USD 0.15/0.60 off-peak and 0.30/1.20 peak per million tokens, matching our retained October 6 capture. The October 17 capture changed the served version to `DeepSeek-V4.1-Flash-1017` and added Search/Fetch rows. The October 18 Vercel reduction is a gateway quote, not evidence of a direct DeepSeek tariff reduction. These are dated findings, not permanent prices. No missing historical cut is fabricated or backfilled. Tool-only/partial snapshots now fail rather than replacing complete model evidence.

The November 20 pricing capture replaces the model-table introduction with
“Model prices are listed per 1M tokens.” The collector accepts both exact
phrasings and still validates the complete token table, explicit dollar
amounts and time-of-use schedule. The native model rates and all four reviewed
quotes match the previous capture. See the [official pricing page](https://api-docs.deepseek.com/quick_start/pricing/).

On **2026-12-14** ([issue #94](https://github.com/yogenpro/token3/issues/94)),
DeepSeek updated the mutable `deepseek-flash` endpoint's served version from
`DeepSeek-V4.1-Flash-1017` to `DeepSeek-V4.1-Flash-1214` while keeping the same
USD/1M peak/off-peak rates and UTC/Chinese-public-holiday schedule
(`deepseek-v4-pro` remains `DeepSeek-V4-Pro-0813`). Following explicit operator
review, the collector accepts `DeepSeek-V4.1-Flash-1214` under the existing
`deepseek/deepseek-v4.1-flash` offering identity and continues to fail closed on
any unreviewed version or schedule change.

### Fireworks

The generic [List Models schema](https://docs.fireworks.ai/api-reference/list-models) describes `serverlessModes[].skuInfos`, but explicitly notes that pricing is populated by **ListServerlessModels**, not necessarily the generic management listing. The first-party [FireConnect client](https://github.com/fw-ai/fireconnect/blob/main/packages/setup-cli/lib/fireworks/models.mjs) uses `/v1/serverless/models` and opaque `nextPageToken`/`next_page_token` pagination. It documents flat USD decimal amounts and the `LLM input tokens (uncached)`, `LLM input tokens (cached)` and `LLM output tokens` SKU names.

Our collector omits the client's coding-only `use_cases` filter so returned non-coding modalities are retained too. It requires explicit `1M tokens` units for curated rates; structured Money values must specify USD. Missing or malformed base/output rates fail closed, not to zero. Standard/Priority remain separate. Fast, Spot, routers and non-token price dimensions are retained as source-native inventory records without inventing equivalence with existing dashboard offerings. Independently valid full-inventory records can survive a curated-parser error; full-inventory normalization failures retain the last good catalog. Incomplete or malformed pagination triggers an explicit fallback instead.

### Google Vertex

The [Cloud Billing Catalog guide](https://docs.cloud.google.com/billing/v1/how-tos/catalog-api) and [SKU-list reference](https://docs.cloud.google.com/billing/docs/reference/rest/v1/services.skus/list) provide public SKU descriptions, regions, pricing information, units, aggregation rules and tiered rates. Enable the Cloud Billing API for the key's project. The collector discovers the exact `Vertex AI` service, then retrieves all its USD SKU pages; it never filters to the dashboard's selected model aliases.

SKU descriptions alone are **not yet reviewed mappings** for model release, prompt-length band, endpoint geography, service tier or modality. The API data is therefore added to the uncurated inventory while the [official Vertex pricing document](https://cloud.google.com/vertex-ai/generative-ai/pricing) continues to establish existing dashboard quotes. Since the 2026-10-29 investigation, the Gemini document and the separate [Partner Models Pricing page](https://cloud.google.com/model-garden/partner-models/pricing) for Claude are fetched independently. Reviewed quotes use their actual page URL; the assembled transient source payload keeps each exact document body/URL and, when available, the complete API catalog. Native normalization reads both documents even when reviewed parsing fails. A missing required page fails the complete reviewed snapshot while independently fetched evidence remains available; no cross-page guessing or SKU substitution occurs. Legacy single-document fixtures/payloads remain readable. All source URLs are listed and the assembled payload is hashed. API SKU fields are not guessed into token prices or substituted for Gemini Developer API rates. No billing-account or negotiated-pricing endpoint is called.

## Why four document sources remain

Reviewed documented model-list schemas:

- [OpenAI Models API](https://developers.openai.com/api/reference/resources/models/methods/list)
- [Anthropic Models API](https://platform.claude.com/docs/en/api/models/list)
- [Gemini Model resource](https://ai.google.dev/api/models)
- [Groq API reference](https://console.groq.com/docs/api-reference)

Those schemas do not expose list-price fields. This does not prove that no private/internal endpoint exists; it means no suitable official public pricing API was verified for these integrations. Using their pricing-document representations avoids browser automation, but still requires table parsing. We fetch official Markdown where available, retain its pricing rows/billing conditions rather than daily raw copies, and do not call authenticated model APIs merely to obtain the same unpriced identifiers.

## Operational behavior

- API keys are optional collector environment variables (see `.env.example`), never `VITE_` build variables.
- Keys are sent in headers. Authenticated redirects are rejected to prevent forwarding credentials. Keys are not placed in archived URLs or payloads; collection errors redact configured keys.
- Missing credentials/API request failures use an explicit documented-source fallback. `source_kind` and `fallback_reason` are saved to both collector health and the inventory index; the CLI prints the reason. A fallback with valid official prices is not a provider outage under `--strict`.
- Incompatible API pricing is not discarded in favor of a guessed conversion. Independently valid source-native inventory records can be retained; normalization failures keep the last good catalog. Previous curated prices/history remain intact.
- Pagination is bounded, detects repeated/conflicting tokens, and fails before applying partial listings. Full inventory and the curated dashboard remain separate.
- New public raw responses are temporary 7-day debugging artifacts, not committed snapshots. Authenticated model-catalog responses are excluded, known private models are rejected, and credential echoes/errors cannot be persisted. Existing legacy archives are preserved. See [storage and archive-reference policy](data-collection.md).
- Offline tests exercise API formats, pagination, auth-header propagation, fallbacks, failure retention and secret redaction. Live verification requires the corresponding credential; missing keys still produce explicit document fallbacks.

## Live API validation — 2026-10-06

[Successful hosted collection](https://github.com/yogenpro/token3/actions/runs/37429423042):

| Provider | Verified source | Snapshot coverage |
| --- | --- | --- |
| Fireworks | Authenticated `/v1/serverless/models`, no document fallback | 26 model/serving-mode rows: 25 with published monetary rates and one unpriced row |
| Google Vertex | Cloud Billing Catalog API plus reviewed pricing document, no fallback | 9,057 public USD SKUs plus 926 document rows |
| Together | Credential not configured | Existing official-document fallback remains active |

Counts describe that observation, not a fixed list of unique models. Fireworks can omit `pricing` for a product; such records retain native kind/pricing-mode metadata and unknown prices, never an invented zero. Malformed published pricing still fails closed. Its SKU ordering is normalized so reordering does not create price changes. Vertex SKU-to-dashboard mapping remains deferred; API prices are not guessed into canonical offers. All 11 collectors passed; original curated price history and legacy source archive files remained intact. No inference requests or billing-account queries were made.

For future schema troubleshooting, manually dispatch `inspect-fireworks.yml`. `scripts/inspect_fireworks_catalog.py` reports aggregate field shapes/counts and samples only reviewed public model prices. It has read-only repository permissions, does not write dataset files or save authenticated response bodies, and rejects configured credential echoes.

## November 2026 coverage review

The [provider coverage review](provider-coverage-review.md) adds three free public document sources: [Mistral API](https://docs.mistral.ai/inference/pricing), [Meta Model API](https://dev.meta.ai/docs/pricing-rate-limits.md) and [Moonshot AI](https://platform.kimi.ai/docs/pricing/chat). Mistral checks the rendered currency and tier controls and validates exact model IDs, units and rates against the pricing table’s serialized data. Meta selects Standard mode by its exact per-1M-token header independently of Contributor discounts and column order; duplicate or changed headers and incomplete token components fail closed. Kimi tables are read from serialized HTML literals without JavaScript/MDX execution; its Markdown version omits them. Native records include unreviewed rows and billing/access rules. Exact source bindings, prompt bands, thinking modes, introductory schedules and TTLs remain separate. That review expanded current collection to 29 groups while retaining the original 26-group historical scope. Current collection subsequently reached 47 groups, and the separately authorized [November 5 backfill](recent-provider-history.md) expands selected historical recovery to those 47 groups. No additional key, inference call, paid service or release gate is introduced.

## Additional provider and model coverage

The [current expansion](provider-model-expansion.md) adds 18 public billing/model-document groups, with five separately reviewed token sources. Cerebras uses its unauthenticated default-format public model feed plus its exact USD/token documentation witness; Castform uses its explicit USD per-million fields while retaining training separately. Arcee validates exact USD/1M headers. Perplexity selects only bounded Agent API IDs, retaining Orchestrator private-preview and legacy search billing separately. Upstage requires both versioned model-document prices and the pricing page’s explicit USD currency setting. Other new document prices, media/credit units, decision models and limited product guides remain native-only. Official-source fixture hashes and exact reviewed bindings are recorded independently of discovery. No new key or inference endpoint is needed.
