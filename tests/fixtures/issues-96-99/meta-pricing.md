# Pricing and rate limits

Use our models with pay-as-you-go billing on Meta Model API and in [Muse Code](https://dev.meta.ai/docs/muse-code), or in Muse Code with a monthly [subscription](https://dev.meta.ai/docs/muse-code/subscriptions). This page covers pay-as-you-go: Model API bills the reasoning models ([Muse Wonder](https://dev.meta.ai/docs/muse-wonder), [Muse Spark](https://dev.meta.ai/docs/muse-spark), and [Muse Ember](https://dev.meta.ai/docs/muse-ember)) per token, image generation per image, [Muse Voice Transcribe](https://dev.meta.ai/docs/speech-to-text) by the hour of audio processed, and [Segment Anything Model](https://dev.meta.ai/docs/sam/overview) (SAM) per image or video frame segmented, with no minimums or upfront commitment.

## Pricing modes

There are two modes. Standard mode uses standard pricing. Contributor mode, available only with a Muse Code subscription, offers more usage in exchange for permission to use your content — the prompts, code, files, and context you send, plus the model responses you get back — to train future Meta models.

### Standard mode

In Standard mode, you pay standard prices and your content is not used to train Meta models. Every model on this page is available in Standard mode, and on Model API it's the only mode.

### Contributor mode

Contributor mode is available only in [Muse Code](https://dev.meta.ai/docs/muse-code), with a subscription. Subscriptions default to Contributor mode, and you can turn it on or off in settings; see [Contributor mode in Muse Code](https://dev.meta.ai/docs/muse-code/subscriptions#contributor-mode).

> **NOTE: Contributor mode is no longer available on Model API**
>
> The Contributor-mode variants of Muse Spark, `muse-spark-1.3-contributor` and `muse-spark-1.2-contributor`, were removed from Model API and Muse Code pay-as-you-go on December 16, 2026, and requests to them fail. Muse Spark 1.3 and 1.2 remain available in Standard mode: change the model ID to `muse-spark-1.3` or `muse-spark-1.2`. For a lower-cost model, try [Muse Ember 1.1](https://dev.meta.ai/docs/muse-ember) and compare [its rates](https://dev.meta.ai/docs/pricing-rate-limits#muse-ember-pricing).

## Model pricing

### Muse Wonder

Model: `muse-wonder-1.0`.

| Usage        | Standard mode (per 1M tokens) |
| :----------- | :---------------------------- |
| Cached input | $0.20                         |
| Input        | $4.00                         |
| Output       | $20.00                        |

### Muse Spark

Models: `muse-spark-1.3`, `muse-spark-1.2`, and `muse-spark-1.1`, in Standard mode.

| Usage        | Standard mode (per 1M tokens) |
| :----------- | :---------------------------- |
| Cached input | $0.15                         |
| Input        | $1.25                         |
| Output       | $4.25                         |

### Muse Ember

Models: `muse-ember-1.1` and `muse-ember-1.0`, in Standard mode only.

Muse Ember 1.0 (`muse-ember-1.0`) bills requests with more than 200K input tokens at higher long-context rates. Muse Ember 1.1 has no long-context rates: it charges the same rate at any context length.

Muse Ember 1.1 (`muse-ember-1.1`) rates:

| Usage        | Standard mode (per 1M tokens) |
| :----------- | :---------------------------- |
| Cached input | $0.002                        |
| Input        | $0.07                         |
| Output       | $0.35                         |

Muse Ember 1.0 (`muse-ember-1.0`) has two price tiers, and the input tokens in your API request set the tier, cached tokens included. When a request continues a stored conversation with `previous_response_id`, its input includes that conversation. A request with up to 200K input tokens is billed at the rates in the "Up to 200K input tokens" column. A request with more is billed at the long-context rates in full, not only for the tokens past 200K. Your invoice and usage dashboard list the two tiers separately.

| Usage        | Up to 200K input tokens (per 1M tokens) | Over 200K input tokens (per 1M tokens) |
| :----------- | :-------------------------------------- | :------------------------------------- |
| Cached input | $0.004                                  | $0.012                                 |
| Input        | $0.10                                   | $0.30                                  |
| Output       | $0.50                                   | $1.50                                  |

### Token pricing notes

These apply to the reasoning models above.

- **Cached input costs less**: When part of your prompt matches a [cached prefix](https://dev.meta.ai/docs/prompt-caching), you pay the cached-input rate for those tokens. Check `cached_tokens` in the response to see how many were served from cache.
- **No long-context premium on Muse Wonder, Muse Spark, and Muse Ember 1.1**: you pay the same rate whether your context window is mostly empty or almost full. Muse Ember 1.0 bills requests with more than 200K input tokens at higher rates; see [Muse Ember pricing](https://dev.meta.ai/docs/pricing-rate-limits#muse-ember-pricing).
- **Web search grounding**: **$2.50 per 1,000 search queries**, in addition to the request's token cost. This applies to the [`web_search` tool](https://dev.meta.ai/docs/search-grounding) on the reasoning models, Muse Wonder, Muse Spark, and Muse Ember.

> **NOTE: Muse Image search is included**
>
> [Muse Image](https://dev.meta.ai/docs/image-generation)'s built-in web and image search is part of its per-image price and isn't charged separately. See [Muse Image pricing](https://dev.meta.ai/docs/pricing-rate-limits#image-generation).
