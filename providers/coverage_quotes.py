"""Exact source-bound selections for the current provider coverage expansion."""
import json
import re
from datetime import date
from decimal import Decimal

from .common import HTMLTables, markdown_tables, money, number, observation, provider_aliases
from .comparison_expansion import exact_rows
from .public_pricing import require_models, section, unique_records
from .policy import excluded_model_ids

REVIEWED_PROVIDERS = frozenset(("arcee", "castform", "cerebras", "perplexity", "upstage"))
NOTES = "Selected text-token API rates only. Tools, storage, training, subscriptions, purchase bonuses and tax are excluded. Unknown cache rates and workload limits are not inferred. "
AGENT_MODELS = "https://docs.perplexity.ai/docs/agent-api/models.md"
CEREBRAS_MODELS = "https://api.cerebras.ai/public/v1/models"
CEREBRAS_UNITS = "https://inference-docs.cerebras.ai/api-reference/models/public-models.md"
UPSTAGE_PRICES = "https://www.upstage.ai/pricing/api"
UPSTAGE_COMPATIBILITY = "https://console.upstage.ai/docs/capabilities/generate/chat.md"
UPSTAGE_COMPATIBILITY_LINE = (
    "> `solar-pro4` and `solar-mini4`, along with their snapshots `solar-pro4-260806` and "
    "`solar-mini4-260922`, are the previous names of `solar-pro-4` and `solar-mini-4`. "
    "They continue to work, so existing integrations need no changes."
)
UPSTAGE_COMPATIBILITY_REVISED_LINE = (
    "> `solar-pro4` and `solar-mini4`, along with the snapshot `solar-pro4-260806`, are the previous "
    "names of `solar-pro-4` and `solar-mini-4`. They continue to work, so existing integrations need no changes."
)
UPSTAGE_PRO_COMPATIBILITY_LINE = (
    "> `solar-pro4` and its snapshot `solar-pro4-260806` are the previous names of `solar-pro-4` "
    "and `solar-pro-4-260806`. They continue to work, so existing integrations need no changes."
)
UPSTAGE_MINI_HISTORY_WITNESSES = (UPSTAGE_COMPATIBILITY_REVISED_LINE, UPSTAGE_PRO_COMPATIBILITY_LINE)
UPSTAGE_VERSION_HISTORY = "https://console.upstage.ai/docs/models/history.md"
UPSTAGE_MINI_ID = "solar-mini4-260922"
UPSTAGE_MINI_SUNSET = date(2026, 12, 30)
UPSTAGE_MINI_HISTORY_LINE = (
    "> This version will be fully deprecated on **December 30, 2026 (KST)**. Requests naming it, including "
    "its previous name `solar-mini4-260922`, will return an error after that date. Starting **December 3, "
    "2026 (KST)**, the `solar-mini-4` and `solar-mini4` aliases point to `solar-mini-4-5`. To keep using "
    "Solar Mini 4 until this version is deprecated, name this version directly. Please migrate to the "
    "`solar-mini-4-5` alias."
)
UPSTAGE_VERSIONS = {
    "solar-pro4-260806": ("https://console.upstage.ai/docs/models/solar-pro-4.md", "solar-pro4",
                         "solar-pro-4-260806", "solar-pro-4"),
    UPSTAGE_MINI_ID: ("https://console.upstage.ai/docs/models/solar-mini-4.md", "solar-mini4",
                          "solar-mini-4-260922", "solar-mini-4"),
}
DOLLAR_AMOUNT = r"\$([0-9]+(?:\.[0-9]+)?)"


def document(payload, url):
    docs = [d for d in payload.get("documents", []) if d.get("source_url") == url]
    if len(docs) != 1 or not isinstance(docs[0].get("body"), str):
        raise ValueError("Required billing source is missing or repeated: " + url)
    return docs[0]["body"]


def quote(provider, mid, rates, source, notes, **metadata):
    return observation(provider, mid, number(rates[0]), number(rates[1]), source,
        cache_read_per_million=None if len(rates) < 3 or rates[2] is None else number(rates[2]),
        pricing_notes=NOTES + notes, **metadata)


def upstage_rates(body, mid, legacy_alias, published_id, published_alias, payload, as_of):
    headings = section(body, "Versions").splitlines()
    legacy = f"### {mid} (Alias: {legacy_alias})"
    current = f"### {published_id} (Alias: {published_alias})"
    pinned = f"### {published_id}"
    mini = mid == UPSTAGE_MINI_ID
    expected_headings = (legacy, current, pinned) if mini else (legacy, current)
    selected = [line for line in headings if line in expected_headings]
    if len(selected) != 1:
        raise ValueError("Upstage current version/alias binding changed")
    heading = selected[0]
    current_capture = any(d.get("source_url") == UPSTAGE_COMPATIBILITY for d in payload.get("documents", []))
    if mini and as_of is not None and as_of >= UPSTAGE_MINI_SUNSET:
        raise ValueError("Upstage Solar Mini 4 snapshot reached its announced sunset; source review required")
    if heading != legacy or current_capture:
        compatibility = [line for line in document(payload, UPSTAGE_COMPATIBILITY).splitlines()
                         if line in (UPSTAGE_COMPATIBILITY_LINE, *UPSTAGE_MINI_HISTORY_WITNESSES)]
        if len(compatibility) != 1:
            raise ValueError("Upstage legacy ID compatibility needs a current source witness")
        witness_line = compatibility[0]
        if mini and (heading == pinned) != (witness_line == UPSTAGE_PRO_COMPATIBILITY_LINE):
            raise ValueError("Upstage Solar Mini 4 version heading disagrees with alias compatibility")
        if mini and witness_line in UPSTAGE_MINI_HISTORY_WITNESSES:
            witness = payload.get("version_history")
            if (not isinstance(witness, dict) or witness.get("source_url") != UPSTAGE_VERSION_HISTORY
                    or not isinstance(witness.get("body"), str)):
                raise ValueError("Upstage Solar Mini 4 requires the official version history witness")
            history = witness["body"]
            title = f"{published_id} (Deprecated)"
            if (history.splitlines().count(f"### {title}") != 1
                    or section(history, title, 3).splitlines().count(UPSTAGE_MINI_HISTORY_LINE) != 1):
                raise ValueError("Upstage Solar Mini 4 snapshot compatibility or sunset changed")

    summary_rates = re.findall(
        rf"(?m)^- \*\*Price\*\*: {DOLLAR_AMOUNT}/1M tokens \((Input Token|Output Token|Cached Token)\)$", body,
    )
    if len(summary_rates) != 3 or len({label for _, label in summary_rates}) != 3:
        raise ValueError("Upstage selected per-million token fields changed")
    rates = {label: number(value) for value, label in summary_rates}
    summary = [rates[k] for k in ("Input Token", "Output Token", "Cached Token")]

    list_sections = body.splitlines().count("## List price")
    if heading == legacy and not current_capture and not list_sections:
        # Original public layout put the list amounts in the summary fields.
        return summary
    list_price = re.fullmatch(
        rf"{DOLLAR_AMOUNT} input / {DOLLAR_AMOUNT} output / {DOLLAR_AMOUNT} cached per 1M tokens\."
        r"( A promotional discount is currently applied\.|"
        r" For any active promotional discounts, see \[Pricing\]\(https://www\.upstage\.ai/pricing/api(?:\?[^)\s]+)?\)\.)?",
        section(body, "List price").strip(),
    )
    if list_sections != 1 or not list_price:
        raise ValueError("Upstage selected list-price scope changed")
    base = [number(value) for value in list_price.groups()[:3]]
    if ((not list_price[4] and summary != base)
            or (list_price[4] and any(active > listed for active, listed in zip(summary, base)))):
        raise ValueError("Upstage promotional and list-priced fields disagree")
    return base


def reviewed_quotes(provider, payload, aliases, as_of=None):
    aliases = provider_aliases(aliases, provider)
    aliases = {mid: canonical for mid, canonical in aliases.items() if mid not in excluded_model_ids(provider)}
    records = []
    if provider == "cerebras":
        units = document(payload, CEREBRAS_UNITS)
        if "Pricing per token in USD." not in units or "Cost per prompt token." not in units:
            raise ValueError("Cerebras default-feed billing units changed")
        for mid, row in exact_rows(payload["catalog"]["data"], "id", aliases).items():
            pricing = row.get("pricing")
            if not isinstance(pricing, dict) or set(pricing) != {"prompt", "completion"}:
                raise ValueError("Cerebras price components require review")
            if row.get("deprecated") is not False or row.get("preview") is not False:
                raise ValueError("Cerebras selected access/lifecycle changed")
            rates = [Decimal(str(pricing[k])) * 1000000 for k in ("prompt", "completion")]
            records.append(quote(provider, mid, rates, CEREBRAS_MODELS,
                "Cerebras Shared Inference advertised default USD/token pricing. Free/paid limits differ; Qwen feed and paid-reference limits disagree, so quote capacities remain unverified. Dedicated inference is separate.",
                region="Shared Inference", quantization=row.get("quantization")))
    elif provider == "castform":
        for mid, row in exact_rows(payload["catalog"]["data"], "model", aliases).items():
            if set(row) != {"model", "input_per_1m_tokens", "output_per_1m_tokens", "currency"} or row["currency"] != "USD":
                raise ValueError("Castform selected inference scope requires review")
            records.append(quote(provider, mid, [row["input_per_1m_tokens"], row["output_per_1m_tokens"]],
                "https://api.castform.com/v1/pricing",
                "Castform advertised inference USD per million tokens, independently of upstream billing. Training is a separate product. No upstream context limit, cache fee, prompt band or serving precision is inferred.", region="advertised inference API"))
    elif provider == "arcee":
        source = "https://docs.arcee.ai/get-started/pricing.md"
        body = document(payload, source)
        if "All prices are in USD." not in body or "Prices per 1M Tokens." not in body:
            raise ValueError("Arcee currency or token denominator changed")
        parser = HTMLTables()
        parser.feed(body)
        header = None
        for cells in parser.rows:
            if cells and cells[0] == "Model Name":
                header = cells
            elif cells and cells[0] in aliases:
                if header != ["Model Name", "Input", "Output", "Cached Input"] or len(cells) != 4:
                    raise ValueError("Arcee selected table headers changed")
                records.append(quote(provider, cells[0], [money(cells[1]), money(cells[2]), money(cells[3])], source,
                    "Arcee Platform USD per million tokens, with exact advertised served IDs. This is an Arcee billing offer, not an inferred direct creator price.", region="Arcee Platform"))
    elif provider == "perplexity":
        from scripts.public_inventory import unquote_tabs
        body = document(payload, AGENT_MODELS)
        if '"currency": "USD"' not in body:
            raise ValueError("Agent API's documented billing currency requires review")
        if len(re.findall(r"(?m)^## Available Models\s*$", body)) != 1:
            raise ValueError("Perplexity Available Models section missing or repeated")
        for headers, cells in markdown_tables(unquote_tabs(section(body, "Available Models"))):
            mid = cells[0].strip("`")
            if mid not in aliases:
                continue
            if headers != ["Model", "Input (\\$/1M)", "Output (\\$/1M)", "Cache read (\\$/1M)", "Service tiers", "Docs"] or cells[4] != "—":
                raise ValueError("Perplexity selected default token scope changed")
            if any(not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value) for value in cells[1:4]):
                raise ValueError("Perplexity selected token rates became conditional")
            records.append(quote(provider, mid, cells[1:4], AGENT_MODELS,
                "Perplexity Agent API default USD per million tokens; the source's response cost identifies USD. Perplexity-hosted IDs identify the serving/billing source, not the model creator. Optional tool fees are separate. Orchestrator private-preview rates and legacy Sonar search/request fees are not substituted.", region="Agent API default"))
    elif provider == "upstage":
        prices = document(payload, UPSTAGE_PRICES)
        marker = re.search(r"window\.__WEBFLOW_CURRENCY_SETTINGS\s*=\s*", prices)
        if not marker:
            raise ValueError("Upstage pricing-page currency witness missing")
        currency, _ = json.JSONDecoder().raw_decode(prices[marker.end():])
        if currency.get("currencyCode") != "USD" or currency.get("symbol") != "$":
            raise ValueError("Upstage published pricing currency changed")
        for mid in aliases:
            if mid not in UPSTAGE_VERSIONS:
                raise ValueError("Unreviewed Upstage served version")
            source, legacy_alias, published_id, published_alias = UPSTAGE_VERSIONS[mid]
            rates = upstage_rates(document(payload, source), mid, legacy_alias, published_id, published_alias, payload, as_of)
            records.append(quote(provider, mid, rates, source,
                "Published Upstage Console API list rates. A separate review is required for promotional scheduling "
                "and applicability. Contributor, prepaid bonus credits, taxes and Studio subscriptions are separate. "
                "The quote is excluded from workload estimates and cheapest-price results.",
                region="Upstage Console API", pricing_scope_unverified=True))
    else:
        raise ValueError("No comparable quote selection for this provider")
    require_models(records, aliases.keys(), aliases)
    if not records:
        raise ValueError("No explicitly reviewed current-source quotes")
    # Duplicate selected rows are ambiguous even if their amounts are equal.
    if len({(r["provider_model_id"], r["service_tier"], r["region"]) for r in records}) != len(records):
        raise ValueError("Duplicate selected current-source quote")
    return unique_records(records)
