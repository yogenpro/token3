"""Separately reviewed billing interpretations; never promote native records.

Every enrolled source ID needs an exact catalog binding. Prices come only from
the fetched source. Unsupported modalities, billing rules and routes fail closed.
"""
import re
from decimal import Decimal
from html.parser import HTMLParser

from .common import HTMLTables, markdown_tables, money, number, observation
from .deepseek_pricing import Tables, expand, parse_models
from .openrouter_catalog import complete_model_ids
from .public_pricing import require_models, section
from .policy import excluded_model_ids

PROVIDERS = frozenset(("openrouter", "alibaba", "huggingface", "snowflake", "cloudflare",
                       "databricks", "oracle", "nebius", "xai", "zai", "ovhcloud", "scaleway", "minimax", "deepseek"))
NOTES = "Selected text-token list rates. Tools, storage, cache writes, subscriptions, account fees, tax and negotiated discounts are excluded from workload estimates. "
OVHCLOUD_EUR_CARDS = 'https://www.ovhcloud.com/en-ie/public-cloud/ai-endpoints/catalog/'
OVHCLOUD_LEGACY_CARDS = 'https://www.ovhcloud.com/en/public-cloud/ai-endpoints/catalog/'
SNOWFLAKE_MODEL_AVAILABILITY = 'https://docs.snowflake.com/en/user-guide/snowflake-cortex/model-availability.md'
DEEPSEEK_VERSIONS = {"deepseek-flash": "DeepSeek-V4.1-Flash-1214", "deepseek-v4-pro": "DeepSeek-V4-Pro-0813"}
MINIMAX_LEGACY_PANEL = re.compile(r"^> \[accordion\] Legacy Models\n(?:>[^\n]*(?:\n|$))*", re.M)


def minimax_legacy_markdown(panel):
    """Restore the headings and tables of MiniMax's nested Legacy Models panel."""
    lines = ["### Legacy Models"]
    for line in panel[0].splitlines()[1:]:
        if line.startswith("> > [tab] "):
            lines.append("#### " + line.removeprefix("> > [tab] "))
        elif line.startswith("> > "):
            lines.append(line.removeprefix("> > "))
        else:
            lines.append("" if line in (">", "> >") else line)
    return "\n".join(lines) + "\n"


def quote(provider, mid, rates, source, unit="USD", **metadata):
    result = observation(provider, mid, number(rates[0]), number(rates[1]), source,
        cache_read_per_million=None if len(rates) < 3 or rates[2] is None else number(rates[2]),
        pricing_notes=NOTES + metadata.pop("pricing_notes", ""), **metadata)
    if unit != "USD":
        result.update(quote_unit=unit, currency=unit if unit == "EUR" else None)
    return result


def exact_rows(rows, key, aliases):
    selected = {}
    for row in rows:
        mid = row.get(key)
        if mid in aliases:
            if mid in selected:
                raise ValueError("Duplicate reviewed source ID: " + mid)
            selected[mid] = row
    if set(selected) != set(aliases):
        raise ValueError("Incomplete reviewed source IDs: " + ", ".join(sorted(set(aliases) - set(selected))))
    return selected


def api_quotes(provider, payload, aliases, source):
    records = []
    catalog = payload["catalog"]
    if isinstance(catalog,dict) and catalog.get('currency') not in (None,'USD'):
        raise ValueError("Reviewed API catalog currency changed")
    if provider == "openrouter":
        for mid, row in exact_rows(catalog["data"], "id", aliases).items():
            pricing = row["pricing"]
            if row.get('currency') not in (None,'USD'):
                raise ValueError("Reviewed OpenRouter currency changed")
            if set(pricing) - {"prompt", "completion", "input_cache_read", "input_cache_write"}:
                raise ValueError("Unreviewed gateway price component")
            if row["architecture"]["output_modalities"] != ["text"]:
                raise ValueError("Reviewed gateway output modality changed")
            rates = [number(pricing[k]) * 1000000 for k in ("prompt", "completion")]
            rates.append(None if pricing.get("input_cache_read") is None else number(pricing["input_cache_read"]) * 1000000)
            records.append(quote(provider, mid, rates, source,
                region="advertised default gateway route", context_window=row.get("context_length"),
                max_output_tokens=(row.get("top_provider") or {}).get("max_completion_tokens"),
                pricing_notes="OpenRouter advertised USD/token gateway prices; no selected supplier or guaranteed route. Credit-purchase fees are additional. Dynamic/router and conditional rates are excluded."))
    elif provider == "huggingface":
        for mid, row in exact_rows(catalog["data"], "id", aliases).items():
            if row.get('architecture', {}).get('output_modalities') != ['text'] or 'text' not in row.get('architecture', {}).get('input_modalities', []):
                raise ValueError("Reviewed Hugging Face text modality changed")
            # One explicitly selected routed supplier per model, rather than
            # silently choosing the cheapest available supplier on each run.
            routes = [p for p in row["providers"] if p["provider"] == "novita"]
            if len(routes) != 1 or routes[0].get("status") != "live":
                raise ValueError("Reviewed Hugging Face Novita route missing or unavailable")
            route = routes[0]
            if set(route["pricing"]) != {"input", "output"}:
                raise ValueError("Unsupported Hugging Face route pricing")
            records.append(quote(provider, mid, [route["pricing"][k] for k in ("input", "output")], source,
                context_window=route.get("context_length"), region="Hugging Face routed via novita",
                pricing_notes="Hugging Face routed Novita billing, USD per million tokens; not a direct Novita quote or automatic route. Included credits are excluded."))
    elif provider == "nebius":
        if any(row.get('status') != 'active' for row in catalog if any(f.get('model_id') in aliases for f in row['flavors'])):
            raise ValueError("Reviewed Nebius model is not active")
        rows = [flavor for row in catalog for flavor in row["flavors"]]
        for mid, row in exact_rows(rows, "model_id", aliases).items():
            if row["label"] != "cheap" or row.get("external_provider") is not False:
                raise ValueError("Nebius reviewed flavor changed")
            rates = [row[k] for k in ("input_price_per_million_tokens", "output_price_per_million_tokens")]
            rates.append(row.get("input_cached_price_per_million_tokens"))
            regions = row["regions"]
            reviewed_regions = {
                "deepseek-ai/DeepSeek-V4-Pro-0813": {"uk-south1"},
                "openai/gpt-oss-120b": {"eu-north1"},
                "Qwen/Qwen3.8-27B": {"us-central1"},
                "zai-org/GLM-5.3": {"us-north1"},
                "zai-org/GLM-5.3-Flash": {"us-north1"},
            }
            if not regions or len({r['name'] for r in regions}) != len(regions):
                raise ValueError("Invalid Nebius regions")
            if {r['name'] for r in regions} != reviewed_regions[mid]:
                raise ValueError("Nebius region scope requires new review")
            for region in regions:
                records.append(quote(provider, mid, rates, source, context_window=row.get("max_model_len"),
                    quantization=row.get("quantization"), variant="cheap", region=region["name"],
                    pricing_notes="Nebius public cheap flavor, USD per million tokens; exact flavor/region/precision preserved."))
    return records


def document(payload):
    if len(payload.get("documents", [])) != 1:
        raise ValueError("Expected exactly one reviewed pricing document")
    return payload["documents"][0]["body"]


def document_quotes(provider, payload, aliases, source):
    body = document(payload)
    records = []
    if provider == "cloudflare":
        rows = markdown_tables(section(body, "LLM model pricing"))
        selected = []
        for headers, cells in rows:
            if cells[0] not in aliases:
                continue
            if headers != ["Model", "Price in Tokens", "Price in Neurons"]:
                raise ValueError("Cloudflare reviewed headers changed")
            rates = {}
            for part in re.split(r"\s*<br\s*/?>\s*", cells[1]):
                match = re.fullmatch(r"\$([0-9.]+) per M (input|output|cached input) tokens", part)
                if not match or match[2] in rates:
                    raise ValueError("Unreviewed Cloudflare token expression")
                rates[match[2]] = number(match[1])
            if not {"input", "output"} <= rates.keys():
                raise ValueError("Incomplete Cloudflare token rates")
            selected.append(cells[0])
            records.append(quote(provider, cells[0], [rates["input"], rates["output"], rates.get("cached input")], source,
                quantization="fp8" if "-fp8" in cells[0] else None,
                variant="fast" if cells[0] == "@cf/meta/llama-3.3-70b-instruct-fp8-fast" else "standard",
                pricing_notes="Published Price in Tokens column, not an inferred neuron conversion. Paid-plan requirements and free allowances are outside estimates."))
        if len(selected) != len(set(selected)):
            raise ValueError("Duplicate Cloudflare quote")
    elif provider == "zai":
        if "All prices are in USD" not in body or "Prices per 1M tokens." not in body:
            raise ValueError("Z.ai denominator/currency missing")
        for headers, cells in markdown_tables(section(body, "Models")):
            if cells[0] not in aliases:
                continue
            if headers != ["Model", "Input", "Cached Input", "Cached Input Storage", "Output"]:
                raise ValueError("Z.ai reviewed token headers changed")
            records.append(quote(provider, cells[0], [money(cells[1]), money(cells[4]), money(cells[2])], source,
                region="international API", pricing_notes="International Z.ai API, USD per million tokens. Cached-input storage promotions are separate; Coding Plan and Chinese Zhipu billing excluded."))
    elif provider == "xai":
        if "All prices are in USD." not in body:
            raise ValueError("xAI pricing currency changed")
        for headers, cells in markdown_tables(section(body, "Text API Pricing", level=3)):
            m = re.fullmatch(r"(grok-4\.[7356]|grok-build-0\.1) \((<|≥) 200k prompt tokens\)", cells[0])
            if not m or m[1] not in aliases:
                continue
            if headers != ["Model", "Context", "Input / 1M tokens", "Cached input / 1M tokens", "Output / 1M tokens"]:
                raise ValueError("xAI token headers changed")
            records.append(quote(provider, m[1], [money(cells[2]), money(cells[4]), money(cells[3])], source,
                min_input_tokens=0 if m[2] == "<" else 200000, max_input_tokens=199999 if m[2] == "<" else None,
                pricing_notes="xAI Standard text pricing, full prompt boundary <200,000 / ≥200,000. Regional, Batch and Priority modifiers excluded. Source context shorthand left unverified."))
        if any(len([r for r in records if r['provider_model_id'] == mid]) != 2 or
               {r['min_input_tokens'] for r in records if r['provider_model_id'] == mid} != {0, 200000}
               for mid in aliases):
            raise ValueError("Incomplete xAI prompt schedule")
    elif provider == "minimax":
        llm = section(body, "LLM")
        panels = list(MINIMAX_LEGACY_PANEL.finditer(llm))
        if len(panels) > 1:
            raise ValueError("MiniMax tier boundary changed")
        if panels:
            llm = minimax_legacy_markdown(panels[0])
            tier_label = "####"
        else:
            llm = re.sub(r"(?m)^> ?", "", llm)
            tier_label = r"\[tab\]"
        llm = re.sub(rf"(?m)^{tier_label} (Standard|Priority)(\\\*)?$",
                     lambda m: "**" + m[1] + "**" + (m[2] or ""), llm)
        headers_expected = ["**Model**", "**Input** \\$ / M tokens", "**Output** \\$ / M tokens", "**Prompt caching Read** \\$ / M tokens"]
        for tier, start, stop in (("standard", "**Standard**", "**Priority**"), ("priority", "**Priority**", "\\* Priority provides")):
            if llm.count(start) != 1 or stop not in llm:
                raise ValueError("MiniMax tier boundary changed")
            block = llm.split(start, 1)[1].split(stop, 1)[0]
            for headers, cells in markdown_tables(block):
                m = re.fullmatch(r"\*\*(MiniMax-M3)\*\* (≤|>) 512k input tokens(?:\\\*)? Permanent 50% off", cells[0])
                if not m or m[1] not in aliases:
                    continue
                if headers != headers_expected:
                    raise ValueError("MiniMax token headers changed")
                rates = []
                for cell in cells[1:]:
                    mprice = re.fullmatch(r"~~\\\$([0-9.]+)~~ \\\$([0-9.]+)", cell)
                    if not mprice or Decimal(mprice[1]) != Decimal(mprice[2]) * 2:
                        raise ValueError("Unreviewed MiniMax discount expression")
                    rates.append(number(mprice[2]))
                records.append(quote(provider, m[1], rates, source, service_tier=tier,
                    min_input_tokens=0 if m[2] == "≤" else 512001, max_input_tokens=512000 if m[2] == "≤" else None,
                    region="international API", pricing_notes="Published permanent 50% discount, Standard/Priority and full-prompt ≤512,000/>512,000 schedules kept separate; no subscription pricing."))
        if len(records) != 4 or {(r['service_tier'],r['min_input_tokens']) for r in records} != {(t,b) for t in ('standard','priority') for b in (0,512001)}:
            raise ValueError("Incomplete MiniMax tier/prompt schedule")
    elif provider == "deepseek":
        expected_schedule = "Peak hours are 01:00 - 04:00 and 06:00 - 10:00 UTC, Monday through Friday, excluding Chinese public holidays. All other hours are off-peak, including weekends and Chinese public holidays in full."
        for row in parse_models(body):
            mid = row['native_id']
            if mid not in aliases:
                continue
            if row['version'] != DEEPSEEK_VERSIONS[mid] or row['schedule'] != expected_schedule:
                raise ValueError("DeepSeek served version or billing schedule requires new review")
            for period in ('PEAK','OFF-PEAK'):
                rates = {r['dimension']:r['amount'] for r in row['rates'] if r['conditions']['time_of_use']==period}
                records.append(quote(provider, mid, [rates[k] for k in ('input','output','cache_read')], source,
                    region=period.lower() + " UTC schedule", variant=period.lower(),
                    pricing_notes="Explicit " + period + " scenario; not inferred current applicability. " + expected_schedule + " Served version " + row['version'] + ". Capacity shorthand remains unverified."))
    return records


def databricks_quotes(payload, aliases, source):
    body = next(d['body'] for d in payload['documents'] if d['source_url'] == source)
    parser = Tables()
    parser.feed(body)
    candidates = [expand(t) for t in parser.tables if t and t[0][0][0] == 'Model' and 'Pay Per Token (DBU Per 1M Tokens)' in [c[0] for c in t[0]]]
    if len(candidates) != 1:
        raise ValueError("Missing unique Databricks Standard token table")
    rows = candidates[0]
    if rows[1] != ['Model','Input','Output','Cache read'] or rows[0] != ['Model'] + ['Pay Per Token (DBU Per 1M Tokens)'] * 3:
        raise ValueError("Databricks merged billing columns changed")
    records = []
    for mid, row in exact_rows([dict(id=r[0], cells=r) for r in rows[2:]], 'id', aliases).items():
        cells = row['cells']
        if len(cells) != 4:
            raise ValueError("Incomplete Databricks token row")
        records.append(quote('databricks', mid, [number(cells[1]),number(cells[2]),None if cells[3]=='-' else number(cells[3])], source, unit="DBU",
            region="native DBU schedule", pricing_notes="DBU per million tokens; no USD-per-DBU assumption. A monetary bill depends on cloud, region and account SKU price. Provisioned/hourly and Batch excluded."))
    return records


def snowflake_table_6b_pages(pdf):
    heading = 'Table 6(b): Snowflake AI Features Table, Cortex Inference with Prompt Caching'
    sections = re.compile(r'^[ \t]*Table 6\([a-z]\):[^\n]*', re.M)
    captions, table_pages = set(), []
    for page in pdf.get('pages', []):
        text = page['text']
        matches = list(sections.finditer(text))
        for index, match in enumerate(matches):
            caption = match.group().strip()
            if not caption.startswith('Table 6(b):'):
                continue
            captions.add(caption)
            end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
            table_pages.append(text[match.end():end])
    if captions not in ({heading}, {heading + ', Cortex Sense'}) or not 1 <= len(table_pages) <= 3:
        raise ValueError("Snowflake complete aligned Table 6(b) unavailable")
    return table_pages


def snowflake_needs_availability(pdf, aliases):
    if not aliases or not isinstance(pdf, dict) or not pdf.get('pages'):
        return False
    try:
        text = '\n'.join(snowflake_table_6b_pages(pdf))
    except ValueError:
        return False
    return any(not re.search(r'^[ \t]*' + re.escape(mid) + r'5[ \t]+', text, re.M) for mid in aliases)


def snowflake_availability_stages(witness, mids):
    if (not isinstance(witness, dict) or witness.get('source_url') != SNOWFLAKE_MODEL_AVAILABILITY
            or not isinstance(witness.get('body'), str)):
        raise ValueError("Snowflake Table 6(b) requires the official model availability witness")
    body = witness['body']
    if any(token not in body for token in ('%cm% GA.', '\\* Public preview.', '\\*\\* Private preview')):
        raise ValueError("Snowflake model availability legend requires review")
    products = section(body, "Product availability")
    tables = re.findall(r'<thead\b[^>]*>.*?</thead>\s*<tbody\b[^>]*>.*?</tbody>', products, re.S | re.I)
    if not tables:
        raise ValueError("Snowflake model availability tables are missing")
    stages = {}
    for table_html in tables:
        parser = HTMLTables()
        parser.feed("<table>" + table_html + "</table>")
        parser.close()
        if not parser.rows:
            continue
        header = parser.rows[0]
        if not header or header[0] != 'Model' or 'Cortex Inference' not in header:
            raise ValueError("Snowflake model availability table headers changed")
        cortex_index = header.index('Cortex Inference')
        for cells in parser.rows[1:]:
            if not cells:
                continue
            model = cells[0].strip().strip('`')
            if model not in mids:
                continue
            if len(cells) != len(header):
                raise ValueError("Snowflake model availability row is incomplete: " + model)
            if model in stages:
                raise ValueError("Duplicate Snowflake model availability row: " + model)
            marker = cells[cortex_index].strip()
            if marker == '%cm%':
                stages[model] = 'standard'
            elif marker == '\\*':
                stages[model] = 'preview'
            else:
                raise ValueError("Unsupported Snowflake Cortex Inference release stage: " + model)
    if set(stages) != set(mids):
        raise ValueError("Missing Snowflake model availability row: " + ", ".join(sorted(set(mids) - set(stages))))
    return stages


def snowflake_has_six_column_header(page):
    stacked = re.compile(
        r'\s*Snowflake-managed compute \(AI Credits per one million Tokens\)[ \t]*\n'
        r'[ \t]*Model[ \t]+Cache Write[ \t]+Cache Write[ \t]*\n'
        r'[ \t]*Input[ \t]+Output[ \t]+Cache Write[ \t]+\(5-minute\)[ \t]+\(60-minute\)[ \t]+Cache Read[ \t]*\n'
    )
    if stacked.match(page):
        return True
    inline = re.compile(
        r'\s*Snowflake-managed compute \(AI Credits per one million Tokens\)[ \t]*\n'
        r'([ \t]*Model[ \t]+Input[ \t]+Output[ \t]+Cache Write[ \t]+Cache Write[ \t]+Cache Write[ \t]+Cache Read[ \t]*)\n'
        r'([ \t]*\(5-minute\)[ \t]+\(60-minute\)[ \t]*)\n'
    ).match(page)
    if not inline:
        return False
    line1, line2 = inline.group(1), inline.group(2)
    writes = [m.span() for m in re.finditer(r'Cache Write', line1)]
    read = re.search(r'Cache Read', line1)
    m5 = re.search(r'\(5-minute\)', line2)
    m60 = re.search(r'\(60-minute\)', line2)
    if len(writes) != 3 or not (read and m5 and m60):
        return False
    # Require (5-minute) and (60-minute) to align directly under the 2nd and 3rd Cache Write columns.
    (_, cw1_end), (cw2_start, cw2_end), (cw3_start, cw3_end) = writes
    return (
        cw1_end < m5.start() < cw2_end and cw2_start < m5.end()
        and cw2_end < m60.start() < cw3_end and cw3_start < m60.end() < read.start()
    )


def snowflake_has_previews_clause(pdf):
    pages = pdf.get('pages', [])
    all_text = '\n'.join(p['text'] for p in pages)
    if re.search(
        r'Service\s+Consumption\s+Table\s+applies\s+to\s+Previews,\s+provided\s+that\s+'
        r'Previews\s+may\s+be\s+subject\s+to\s+different\s+pricing',
        all_text,
    ):
        return True
    # When the sentence wraps across a page break, allow only numbered bottom-of-page
    # footnotes and the page number before the continuation on the next consecutive page.
    prefix = re.compile(r'Service\s+Consumption\s+Table\s+applies\s+to\s+Previews,\s+provided\s+that[ \t]*$')
    suffix = re.compile(r'^\s*Previews\s+may\s+be\s+subject\s+to\s+different\s+pricing\b')
    for prev, nxt in zip(pages, pages[1:]):
        if nxt.get('page') != prev.get('page', -10) + 1 or not suffix.match(nxt['text']):
            continue
        lines = prev['text'].splitlines()
        match_idx = next((i for i, line in enumerate(lines) if prefix.search(line)), None)
        if match_idx is None:
            continue
        tail_lines = lines[match_idx + 1:]
        while tail_lines and not tail_lines[-1].strip():
            tail_lines.pop()
        if tail_lines and tail_lines[-1].strip() == str(prev.get('page')):
            tail_lines.pop()
        remainder = '\n'.join(tail_lines).strip()
        if not remainder:
            return True
        paragraphs = [p.strip() for p in re.split(r'\n[ \t]*\n', remainder) if p.strip()]
        if paragraphs and all(re.match(r'^\d+[ \t]+\S', p) for p in paragraphs):
            return True
    return False


def snowflake_quotes(payload, aliases, source):
    pdf = payload.get('pdf_document') or {}
    all_text = '\n'.join(p['text'] for p in pdf.get('pages', []))
    table_pages = snowflake_table_6b_pages(pdf)
    headers_4 = re.compile(r'\s*Model[ \t]+Snowflake-managed compute \(AI Credits per one million Tokens\)'
                           r'\s*Input[ \t]+Output[ \t]+Cache Write[ \t]+Cache Read[ \t]*\n')
    if all(headers_4.match(page) for page in table_pages):
        split_cache_writes = False
    elif all(snowflake_has_six_column_header(page) for page in table_pages):
        split_cache_writes = True
    else:
        raise ValueError("Snowflake credit unit/columns changed")
    text = '\n'.join(table_pages)
    amount = r'[0-9]+(?:\.[0-9]+)?'
    if split_cache_writes:
        amounts = rf'({amount})[ \t]+({amount})[ \t]+({amount}|-)[ \t]+({amount}|-)[ \t]+({amount}|-)[ \t]+({amount})[ \t]*$'
    else:
        amounts = rf'({amount})[ \t]+({amount})[ \t]+({amount}|-)[ \t]+({amount})[ \t]*$'
    matched = {}
    legacy_mids, bare_mids = set(), set()
    for mid in aliases:
        # Match either the legacy superscript-5 Preview marker or an exact bare
        # model ID (when Table 6(b) omits per-row footnotes and release stages
        # are witnessed by official model-availability docs). Other footnotes
        # or long-context suffixes still fail review.
        legacy_matches = re.findall(r'^[ \t]*' + re.escape(mid) + r'5[ \t]+' + amounts, text, re.M)
        bare_matches = re.findall(r'^[ \t]*' + re.escape(mid) + r'[ \t]+' + amounts, text, re.M)
        if len(legacy_matches) + len(bare_matches) != 1:
            raise ValueError("Missing or ambiguous Snowflake reviewed model row: " + mid)
        if legacy_matches:
            legacy_mids.add(mid)
            matched[mid] = legacy_matches[0]
        else:
            bare_mids.add(mid)
            matched[mid] = bare_matches[0]
    if legacy_mids and not re.search(r'\b5\s+This feature is available as a Preview, subject to the Preview Terms', all_text):
        raise ValueError("Snowflake model footnote 5 requires new review")
    stages = {}
    if bare_mids:
        if not snowflake_has_previews_clause(pdf):
            raise ValueError("Snowflake general Previews clause requires new review")
        stages = snowflake_availability_stages(payload.get('model_availability'), bare_mids)
    records = []
    for mid in aliases:
        values = matched[mid]
        if split_cache_writes:
            inp, out, write, write_5m, write_60m, read = values
            if write != '-' and write_5m == '-' and write_60m == '-':
                write_note = "Cache-write amount " + write + " AI Credits/1M is excluded from estimates; retention is unverified."
            elif write == '-' and write_5m != '-' and write_60m != '-':
                write_note = "Cache-write amounts " + write_5m + " (5-minute) and " + write_60m + " (60-minute) AI Credits/1M are excluded from estimates."
            else:
                raise ValueError("Snowflake cache-write scope requires review: " + mid)
        else:
            inp, out, write, read = values
            write_note = "Cache-write amount " + write + " AI Credits/1M is excluded from estimates; retention is unverified."
        if mid in legacy_mids:
            variant = "preview"
            stage_note = "Footnote 5 marks these models Preview, subject to Snowflake Preview Terms; account/region access is unverified."
        elif stages[mid] == "standard":
            variant = "standard"
            stage_note = "Snowflake Cortex model availability lists this model as GA in Cortex Inference; account/region access is unverified."
        else:
            variant = "preview"
            stage_note = "Snowflake Cortex model availability lists this model as Public Preview in Cortex Inference, subject to Snowflake Preview Terms; account/region access is unverified."
        records.append(quote('snowflake', mid, [inp, out, read], pdf['source_url'], unit='AI_CREDIT',
            region="native AI Credit schedule", variant=variant,
            pricing_notes="Table 6(b), AI Credits per million tokens; distinct from Platform Credits. " + stage_note + " USD cost depends on global/regional routing and contract discounts. " + write_note))
    return records


ORACLE_PAIRS = {
    'B112004': ('B112004','B112005','OCI Generative AI - OpenAI - gpt-oss-120b'),
    'B112006': ('B112006','B112007','OCI Generative AI - OpenAI - gpt-oss-20b'),
}


def oracle_quotes(payload, aliases, source):
    rows = payload['catalog']['items']
    records=[]
    for mid in aliases:
        inp,out,prefix=ORACLE_PAIRS[mid]
        rates=[]
        for sku,direction in ((inp,'Input'),(out,'Output')):
            matches=[r for r in rows if r['partNumber']==sku]
            if len(matches)!=1:
                raise ValueError("Missing/duplicate Oracle reviewed SKU")
            row=matches[0]
            if row['displayName'] != prefix + ' - ' + direction + ' Tokens' or row['metricName']!='1,000,000 Tokens':
                raise ValueError("Oracle SKU meaning or unit changed")
            localizations=row['currencyCodeLocalizations']
            if len(localizations)!=1 or localizations[0]['currencyCode']!='USD':
                raise ValueError("Oracle reviewed currency changed")
            prices=localizations[0]['prices']
            if len(prices)!=1 or prices[0]['model']!='PAY_AS_YOU_GO':
                raise ValueError("Oracle price-model changed")
            rates.append(prices[0]['value'])
        records.append(quote('oracle',mid,rates,source,region="public USD PAY_AS_YOU_GO catalog",
            pricing_notes="Explicit paired input/output SKUs " + inp + "/" + out + ", USD per 1,000,000 tokens. Deployment availability and limits are unverified."))
    return records


def scaleway_quotes(payload, aliases, source):
    records=[]
    rows=payload['catalog']['products']
    for mid in aliases:
        selected=[r for r in rows if r['product']==mid and r.get('properties',{}).get('generative_apis',{}).get('consumption_mode')=='realtime' and r.get('locality',{}).get('region')=='fr-par']
        rates={}
        for row in selected:
            kind=row['properties']['generative_apis']['token_type']
            if kind not in ('input_token','output_token'):
                raise ValueError("Unreviewed Scaleway token component")
            if kind in rates or row['product_category']!='Generative APIs' or row['status']!='general_availability' or row['unit_of_measure']!={'size':1000,'unit':'token'}:
                raise ValueError("Scaleway SKU scope changed")
            price=row['price']['retail_price']
            if price['currency_code']!='EUR' or isinstance(price['units'],bool) or not isinstance(price['units'],int) or not isinstance(price['nanos'],int) or not 0<=price['nanos']<1000000000:
                raise ValueError("Invalid Scaleway EUR money")
            rates[kind]=float((Decimal(price['units'])+Decimal(price['nanos'])/1000000000)*1000)
        if set(rates)!={'input_token','output_token'}:
            raise ValueError("Incomplete Scaleway realtime pair")
        records.append(quote('scaleway',mid,[rates['input_token'],rates['output_token']],source,unit='EUR',region='fr-par',
            pricing_notes="EUR retail price per 1,000 tokens ×1,000. Realtime fr-par only; no FX conversion, Batch or dedicated nodes."))
    return records


class PriceCards(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cards=[]
        self.card=None

    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='a' and '/public-cloud/ai-endpoints/catalog/' in attrs.get('href','') and attrs.get('aria-label'):
            if self.card is not None:
                raise ValueError("Nested OVH price card")
            self.card=[attrs['href'],[]]
        if self.card is not None and tag=='br':
            self.card[1].append(' ')

    def handle_data(self,data):
        if self.card is not None:
            self.card[1].append(data)

    def handle_endtag(self,tag):
        if tag=='a' and self.card is not None:
            self.cards.append((self.card[0], ' '.join(self.card[1])))
            self.card=None


def ovhcloud_quotes(payload, aliases, source):
    page=payload['reviewed_price_cards']
    # Historical EUR captures from the default English page remain readable.
    if page['source_url'] not in (OVHCLOUD_EUR_CARDS, OVHCLOUD_LEGACY_CARDS):
        raise ValueError("Unreviewed OVHcloud price-card source")
    parser=PriceCards();parser.feed(page['body'])
    records=[]
    for mid in aliases:
        suffix='/catalog/'+mid+'/'
        matches=[text for href,text in parser.cards if href.endswith(suffix)]
        if len(matches)!=1:
            raise ValueError("Missing/duplicate OVHcloud reviewed EUR price card")
        text=matches[0]
        # Both witnessed layouts state EUR explicitly; the catalog API's
        # currency remains unknown. Do not match fragments of malformed money.
        amounts=re.findall(r'(?<![\w.€$+\-])(?:([0-9]+(?:\.[0-9]+)?)\s*€|€\s*([0-9]+(?:\.[0-9]+)?))\s*/\s*Mtoken\s*\(\s*(input|output)\s*\)',text)
        rates=dict((k,number(suffix or prefix)) for suffix,prefix,k in amounts)
        if len(amounts)!=2 or set(rates)!={'input','output'}:
            raise ValueError("OVHcloud explicit EUR/token price card changed")
        records.append(quote('ovhcloud',mid,[rates['input'],rates['output']],page['source_url'],unit='EUR',region='public EUR price cards',
            pricing_notes="Explicit EUR per million token website price cards. API catalog currency remains unverified and is not inferred from these prices. No FX conversion."))
    return records


QWEN_LABELS = {
    'qwen3.8-max': 'qwen3.8-max > [context caching discount](/en/model-studio/context-cache)',
    'qwen3.8-flash': 'qwen3.8-flash > [context caching discount](/en/model-studio/context-cache)',
    'qwen3.8-27b': 'qwen3.8-27b > [context caching discount](/en/model-studio/context-cache)',
    'qwen3.7-max': 'qwen3.7-max > Currently equivalent to qwen3.7-max-2026-05-20 > [context caching discount](/en/model-studio/context-cache)',
    'qwen3.7-plus': 'qwen3.7-plus > Currently equivalent to qwen3.7-plus-2026-05-26 > [context caching discount](/en/model-studio/context-cache)',
    'qwen3.7-flash': 'qwen3.7-flash > Currently equivalent to qwen3.7-flash-2026-07-15 > 50% [batch inference](/en/model-studio/batch-interfaces-compatible-with-openai) discount > [context caching discount](/en/model-studio/context-cache)',
    'qwen3.5-plus': 'qwen3.5-plus > Currently equivalent to qwen3.5-plus-2026-02-15',
    'qwen3.5-flash': 'qwen3.5-flash > Currently equivalent to qwen3.5-flash-2026-02-23 > 50% [batch inference](/en/model-studio/batch-interfaces-compatible-with-openai) discount > [context caching discount](/en/model-studio/context-cache)',
}

ALIBABA_HEADER_WORDING = {
    'Service Deployment Scope': 'Deployment scope',
    'Pattern': 'Mode',
    'Input token range per request': 'Input tokens per request',
    'Number of input tokens per request': 'Input tokens per request',
    'Input unit price (per million tokens)': 'Input price (per 1 million tokens)',
    'Output unit price (per million tokens)': 'Output price (per 1 million tokens)',
    'Output unit price (per million tokens) > Chain-of-thought + response':
        'Output price (per 1 million tokens) > Chain of thought + answer',
    'Output unit price (per million tokens) > Chain-of-thought and response':
        'Output price (per 1 million tokens) > Chain of thought and answer',
    'Non-thinking mode': 'Non-Thinking mode',
    'Thinking mode (chain-of-thought + response)': 'Thinking mode (chain of thought + answer)',
}
ALIBABA_FLASH_HEADER = [
    'Model ID', 'Deployment scope', 'Mode', 'Input tokens per request',
    'Input price (per 1 million tokens)', 'Output price (per 1 million tokens)',
]


def revised_qwen_labels(label):
    # Construct exact alternate labels with the same source IDs and served versions.
    variants = set()
    for locale in ('en', 'zh'):
        for equiv in ('Current capabilities are equivalent to', 'The current capabilities are equivalent to'):
            for cache_phrase in ('enjoys a discount', 'enjoys discounts'):
                variants.add(
                    label.replace('Currently equivalent to', equiv)
                         .replace('50% [batch inference](/en/model-studio/batch-interfaces-compatible-with-openai) discount',
                                  f'[Batch calls](/{locale}/model-studio/batch-interfaces-compatible-with-openai) at half price')
                         .replace('[context caching discount](/en/model-studio/context-cache)',
                                  f'[Context cache](/{locale}/model-studio/context-cache) {cache_phrase}')
                )
    return variants


def alibaba_singapore_tables(body, aliases):
    # Read inert JSX spans and protect escaped inequalities from HTMLParser.
    view = re.sub(r'(rowSpan|colSpan)=\{(\d+)\}', r'\1="\2"', body.replace('\\<', '&lt;'))
    revised_labels = {variant: (mid, label)
                      for mid, label in QWEN_LABELS.items() if mid in aliases
                      for variant in revised_qwen_labels(label)}
    for block in re.findall(r'<Tab title="Singapore">(.*?)</Tab>', view, re.S):
        parser = Tables()
        parser.feed(block)
        for table in parser.tables:
            rows = expand(table)
            if not rows or not rows[0]:
                continue
            normalized_head = [ALIBABA_HEADER_WORDING.get(cell, cell) for cell in rows[0]]
            flash_table = normalized_head[:-1] == ALIBABA_FLASH_HEADER
            if flash_table:
                # The shared Flash table adds a mode column. Legacy 3.5 rows put
                # original cells before a trailing empty cell; current rows fill Mode.
                rows[0] = normalized_head[:2] + normalized_head[3:]
            for index, cells in enumerate(rows):
                if not cells:
                    continue
                if cells[0] == 'Model ID':
                    if not (flash_table and index == 0):
                        rows[index] = [ALIBABA_HEADER_WORDING.get(cell, cell) for cell in cells]
                    continue
                recognized = revised_labels.get(cells[0])
                if recognized:
                    mid, label = recognized
                    if flash_table and mid in ('qwen3.8-flash', 'qwen3.7-flash', 'qwen3.5-flash'):
                        if len(cells) != 7:
                            raise ValueError('Alibaba Qwen Flash token row is unaligned')
                        if mid == 'qwen3.5-flash' and cells[-1] == '':
                            cells = cells[:-1]
                        elif cells[2] == 'Non-thinking and thinking modes':
                            cells = cells[:2] + cells[3:]
                        else:
                            raise ValueError('Alibaba Qwen Flash deployment/mode/prompt scope changed')
                        rows[index] = cells
                    cells[0] = label
                if (recognized or cells[0] == 'glm-5.3') and len(cells) == 7:
                    if cells[2] == 'Non-thinking and thinking modes':
                        cells[2] = 'Non-Thinking and Thinking modes'
                    if cells[0] == 'glm-5.3' and cells[3] in ('No tier distinction', 'No tiered pricing'):
                        cells[3] = 'flat-rate pricing'
            yield rows


def alibaba_qwen_quotes(body, tables, aliases, source):
    selected = set(QWEN_LABELS) & set(aliases)
    if not selected:
        return []
    band_units = (
        'In the pricing tiers, K means 1,000 and M means 1,000,000.',
        'In the billing ranges, K indicates 1,000 and M indicates 1,000,000.',
        'In billing ranges, K indicates 1,000 and M indicates 1,000,000.',
    )
    if not any(line.startswith(band_units) for line in body.splitlines()):
        raise ValueError('Alibaba token-band multiplier requires review')
    lookup = {QWEN_LABELS[mid]: mid for mid in selected}
    expected_bands = {
        'qwen3.7-flash': [(1, 32000), (32001, 256000), (256001, 1000000)],
        'qwen3.7-plus': [(1, 256000), (256001, 1000000)],
        'qwen3.5-plus': [(1, 256000), (256001, 1000000)],
    }
    bands = {'0<Token≤1M': (1, 1000000), '0<Token≤32K': (1, 32000), '32K<Token≤256K': (32001, 256000),
             '256K<Token≤1M': (256001, 1000000), '0<Token≤256K': (1, 256000)}
    records, seen = [], {mid: [] for mid in selected}
    for rows in tables:
        for cells in rows[1:]:
            mid = lookup.get(cells[0]) if cells else None
            if mid is None:
                continue
            modes = mid in ('qwen3.7-plus', 'qwen3.5-plus')
            mode_column = mid in ('qwen3.8-max', 'qwen3.8-27b', 'qwen3.7-max')
            headers = ['Model ID', 'Deployment scope'] + (['Mode'] if mode_column else []) + ['Input tokens per request', 'Input price (per 1 million tokens)', 'Output price (per 1 million tokens)' + (' > Chain of thought + answer' if mode_column else '')] + (['Output price (per 1 million tokens)'] if modes else [])
            if rows[0][:-1] != headers or not rows[0][-1].startswith('Free quota') or len(cells) != len(headers) + 1:
                raise ValueError('Alibaba Qwen token headers changed')
            if modes and rows[1][:-1] != headers[:4] + ['Non-Thinking mode', 'Thinking mode (chain of thought + answer)']:
                raise ValueError('Alibaba Qwen thinking mode headers changed')
            if cells[1] == 'Global':
                # Alibaba's Singapore tab lists Global (including Chinese mainland)
                # alongside International (excluding Chinese mainland). Reviewed quotes
                # stay pinned to Singapore / International; Global remains native-only.
                continue
            offset = 3 if mode_column else 2
            if cells[1] != 'International' or (mode_column and cells[2] != 'Non-Thinking and Thinking modes') or cells[offset] not in bands:
                raise ValueError('Alibaba Qwen deployment/mode/prompt scope changed')
            band = bands[cells[offset]]
            if band in seen[mid]:
                raise ValueError('Duplicate Alibaba Qwen prompt band')
            seen[mid].append(band)
            rates = []
            for cell in cells[offset+1:offset+3+(1 if modes else 0)]:
                cell = cell.replace('\\', '')
                if mid == 'qwen3.7-plus':
                    discount = (re.fullmatch(r'List price \$([0-9]+(?:\.[0-9]+)?) \(Limited-time 20% off\)', cell)
                                or re.fullmatch(r'Original\$([0-9]+(?:\.[0-9]+)?) \(20% off for a limited time\)', cell)
                                or re.fullmatch(r'Original \$([0-9]+(?:\.[0-9]+)?) \(limited-time 20% discount\)', cell))
                    if not discount:
                        raise ValueError('Alibaba Qwen discount requires review')
                    rates.append(float(Decimal(discount[1]) * Decimal('0.8')))
                else:
                    rates.append(money(cell))
            for index, variant in enumerate(('non-thinking', 'thinking') if modes else ('standard',)):
                records.append(quote('alibaba', mid, [rates[0], rates[1+index]], source,
                    region='Singapore / International', variant=variant, min_input_tokens=band[0], max_input_tokens=band[1],
                    pricing_notes='Model Studio Singapore International USD per million text tokens; full-prompt bands and explicit thinking modes retained. Source identity: ' + QWEN_LABELS[mid] + '. ' +
                    ('Published limited-time 20% discount, with no stated end date; refresh from source rather than assuming continuity. ' if mid == 'qwen3.7-plus' else '') +
                    'Other regions, Batch, free quotas and caching discounts excluded; cache rates remain unknown. Mutable source IDs are not aliases for their dated served versions.'))
    if any(sorted(seen[mid]) != expected_bands.get(mid, [(1, 1000000)]) for mid in selected):
        raise ValueError('Incomplete Alibaba reviewed Qwen snapshot')
    return records


def expanded_quotes(provider,payload,aliases,source):
    if provider in ('huggingface', 'xai'):
        excluded = excluded_model_ids(provider)
        aliases = {mid: canonical for mid, canonical in aliases.items() if mid not in excluded}
    if not aliases:
        raise ValueError("Provider requires explicit reviewed source bindings")
    if provider == 'openrouter':
        present = {row['id'] for row in payload['catalog']['data']}
        if set(aliases) - present:
            # A verified complete public list establishes current gateway
            # availability, not upstream retirement. Reduced/legacy fixtures
            # still require every tracked binding unless completeness is proven.
            present = complete_model_ids(payload['catalog'], source)
            aliases = {mid: canonical for mid, canonical in aliases.items() if mid in present}
            if not aliases:
                raise ValueError("OpenRouter catalog has no reviewed quotes; refusing an empty snapshot")
    if provider in ('openrouter','huggingface','nebius'):
        records=api_quotes(provider,payload,aliases,source)
    elif provider in ('cloudflare','zai','xai','minimax','deepseek'):
        records=document_quotes(provider,payload,aliases,source)
    elif provider=='databricks':records=databricks_quotes(payload,aliases,source)
    elif provider=='snowflake':records=snowflake_quotes(payload,aliases,source)
    elif provider=='oracle':records=oracle_quotes(payload,aliases,source)
    elif provider=='scaleway':records=scaleway_quotes(payload,aliases,source)
    elif provider=='ovhcloud':records=ovhcloud_quotes(payload,aliases,source)
    elif provider=='alibaba':
        records=[]
        body=document(payload)
        qwen_ids = set(QWEN_LABELS) & set(aliases)
        tables = list(alibaba_singapore_tables(body, aliases))
        records.extend(alibaba_qwen_quotes(body, tables, aliases, source))
        glm_aliases = {mid: value for mid, value in aliases.items() if mid not in qwen_ids}
        candidates = [rows for rows in tables if any(row and row[0] in glm_aliases for row in rows[1:])]
        if len(candidates)!=1:
            raise ValueError("Alibaba reviewed Singapore table missing/duplicated")
        rows=candidates[0]
        expected=['Model ID','Deployment scope','Mode','Input tokens per request','Input price (per 1 million tokens)','Output price (per 1 million tokens) > Chain of thought and answer']
        if rows[0][:6]!=expected or len(rows[0])!=7 or not rows[0][6].startswith('Free quota'):
            raise ValueError("Alibaba reviewed token headers changed")
        for mid,row in exact_rows([dict(id=r[0],cells=r) for r in rows[1:]],'id',glm_aliases).items():
            cells=row['cells']
            if len(cells)!=7 or cells[1:4]!=['International','Non-Thinking and Thinking modes','flat-rate pricing']:
                raise ValueError("Alibaba deployment/mode/prompt scope changed")
            records.append(quote(provider,mid,[money(cells[4].replace('\\\\$','$')),money(cells[5].replace('\\\\$','$'))],source,
                region='Singapore / International',pricing_notes="Model Studio Singapore International flat-rate USD/1M schedule for Non-Thinking and Thinking modes. Other regions, free quotas and caching discounts excluded."))
    else:raise ValueError("Unsupported comparison source")
    require_models(records,aliases,aliases)
    identities=[(r['provider_model_id'],r['service_tier'],r['region'],r['variant'],r['min_input_tokens'],r['max_input_tokens']) for r in records]
    if len(identities)!=len(set(identities)):
        raise ValueError("Duplicate reviewed quote scope")
    return records
