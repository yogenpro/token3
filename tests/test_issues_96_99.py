"""Regression tests for December 16 collection failures (issues #96-#99)."""
import hashlib
import json
import re
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest.mock import patch

from providers import gemini, meta, openai
from providers.coverage_expansion import PUBLIC_SOURCES
from providers.coverage_quotes import UPSTAGE_COMPATIBILITY, UPSTAGE_VERSION_HISTORY, reviewed_quotes as coverage_quotes
from providers.expanded import INVENTORY_PROVIDERS
from providers.markdoc import table_markdown
from providers.policy import POLICIES, excluded_model_ids
from providers.reviewed_inventory import reviewed_quotes as expanded_quotes
from scripts.catalog_inventory import normalize_inventory
from scripts.collect import read_history, run
from scripts.normalize import catalog, normalize
from test_coverage_expansion import payload as coverage_payload

FIXTURES = Path(__file__).parent / 'fixtures'
CURRENT = FIXTURES / 'issues-96-99'
GEMINI_EXCLUSIONS = {'gemini-2.5-pro', 'gemini-2.5-flash', 'gemini-4-argon'}
SNOWFLAKE_AVAILABILITY_URL = 'https://docs.snowflake.com/en/user-guide/snowflake-cortex/model-availability.md'
TIME = '2026-12-16T00:00:00Z'  # Fixture-only timestamp, never production data.


class CollectionIssues96Through99Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.aliases = catalog()

    def test_public_excerpts_match_manifest(self):
        manifest = json.loads((CURRENT / 'manifest.json').read_text())
        for filename, entry in manifest.items():
            excerpt = (CURRENT / filename).read_bytes()
            with self.subTest(filename=filename):
                self.assertEqual(len(excerpt), entry['excerpt_bytes'])
                self.assertEqual(hashlib.sha256(excerpt).hexdigest(), entry['excerpt_sha256'])
                self.assertLess(len(excerpt), 64 * 1024)
        pdf = json.loads((CURRENT / 'snowflake-table.json').read_text())
        self.assertEqual(pdf['response_sha256'], manifest['snowflake-table.json']['response_sha256'])

    def test_gemini_html_tables_and_argon_exclusion_preserve_eleven_quotes_and_native_headings(self):
        self.assertEqual(excluded_model_ids('gemini'), GEMINI_EXCLUSIONS)
        deprecations = (CURRENT / 'gemini-deprecations.md.txt').read_text()
        self.assertIn('`gemini-4-argon`', deprecations)
        self.assertIn('December 15, 2026', deprecations)
        self.assertIn('`gemini-4-carbon`', deprecations)

        legacy = (FIXTURES / 'provider-coverage-review/gemini.md').read_text()
        current = (CURRENT / 'gemini-pricing.md.txt').read_text()
        as_of = date(2026, 12, 16)

        # Without the December 16 Argon exclusion, parsing the live HTML-table document fails closed.
        with patch.dict(POLICIES, {'gemini': {'excluded_model_ids': ['gemini-2.5-pro', 'gemini-2.5-flash']}}):
            with self.assertRaisesRegex(ValueError, 'Gemini 4 Argon'):
                gemini.parse(current, self.aliases, as_of=as_of)

        with patch.dict(POLICIES, {'gemini': {}}):
            all_legacy = gemini.parse(legacy, self.aliases, as_of=as_of).records
        expected = [r for r in all_legacy if r['provider_model_id'] not in GEMINI_EXCLUSIONS]
        self.assertEqual(len(expected), 11)

        parsed = gemini.parse(current, self.aliases, as_of=as_of)
        self.assertEqual(parsed.source_sha256, hashlib.sha256(current.encode()).hexdigest())
        self.assertCountEqual(parsed.records, expected)
        self.assertTrue(GEMINI_EXCLUSIONS.isdisjoint({r['provider_model_id'] for r in parsed.records}))

        # Reappearance in a document does not resume excluded quotes automatically.
        self.assertCountEqual(gemini.parse(legacy, self.aliases, as_of=as_of).records, expected)

        # Native inventory restores Markdown heading/tier scopes instead of dropping headings under _DocumentHTML.
        native, _ = normalize_inventory('gemini', current, 'documentation')
        self.assertTrue(native['records'])
        self.assertTrue(all(not r['comparison_eligible'] for r in native['records']))
        self.assertTrue(all(r['scope']['headings'] for r in native['records']))
        self.assertTrue(any(r['scope']['headings'] == ['Gemini Developer API pricing', 'Gemini 3.8 Flash', 'Standard']
                            for r in native['records']))
        self.assertTrue(any(r['scope']['headings'] == ['Gemini Developer API pricing', 'Gemini 4 Carbon', 'Standard']
                            for r in native['records']))

        # Structural table regressions and economic changes fail closed.
        for label, broken in [
            ('nested table', current.replace('<table>', '<table><table>', 1)),
            ('unclosed table', current.rsplit('</table>', 1)[0]),
            ('colspan attribute', current.replace('<th>', '<th colspan="2">', 1)),
            ('pipe in cell', current.replace('$0.75 through', '$0.75 | through', 1)),
            ('changed paid header', current.replace('Paid Tier, per 1M tokens in USD', 'Paid Tier, per 1K tokens in USD')),
            ('changed 200k boundary', current.replace('prompts <= 200k tokens', 'prompts <= 128k tokens')),
            ('missing required model', current.replace('## Gemini 3.8 Flash {#gemini-3.8-flash}', '## Gemini Other {#other}', 1)),
        ]:
            with self.subTest(change=label), self.assertRaises(ValueError):
                gemini.parse(broken, self.aliases, as_of=as_of)

        # Full collector run retains the original gemini-4-argon offering, latest price, history and active flag.
        source_data = FIXTURES.parent.parent / 'data'
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('offerings.json', 'latest_prices.json', 'price_history.csv', 'changes.json'):
                (root / name).write_bytes((source_data / name).read_bytes())
            before = json.loads((root / 'offerings.json').read_text())
            retained = [row for row in before if row['provider'] == 'gemini'
                        and row['provider_model_id'] in GEMINI_EXCLUSIONS]
            self.assertEqual({row['provider_model_id'] for row in retained}, GEMINI_EXCLUSIONS)
            ids = {row['id'] for row in retained}
            old_prices = json.loads((root / 'latest_prices.json').read_text())
            old_history = read_history(root / 'price_history.csv')
            with patch('providers.gemini.fetch_text', return_value=current):
                self.assertEqual(run(root, ['gemini'], strict=True), 0)
            after = json.loads((root / 'offerings.json').read_text())
            self.assertEqual([row for row in after if row['id'] in ids], retained)
            prices = json.loads((root / 'latest_prices.json').read_text())
            self.assertEqual([row for row in prices if row['offering_id'] in ids],
                             [row for row in old_prices if row['offering_id'] in ids])
            self.assertEqual(read_history(root / 'price_history.csv')[:len(old_history)], old_history)

    def test_openai_updated_272k_boundary_wording_preserves_all_33_quotes(self):
        previous = (FIXTURES / 'issue-91/openai-pricing.md').read_text()
        current = (CURRENT / 'openai-pricing.md').read_text()
        expected = openai.parse(previous, self.aliases).records
        actual = openai.parse(current, self.aliases).records
        self.assertEqual(len(expected), 33)
        self.assertCountEqual(actual, expected)

        boundary = 'Use **Short** for up to 272,000 input tokens. Above that, use **Long** where available.'
        self.assertIn(boundary, current)
        for label, broken in [
            ('changed threshold', current.replace('272,000 input tokens', '200,000 input tokens')),
            ('changed token basis', current.replace('272,000 input tokens', '272,000 total tokens')),
            ('missing long clause', current.replace('Above that, use **Long** where available.', '')),
            ('boundary only after standard section', current.replace(boundary, '') + '\n### Batch pricing data\n' + boundary + '\n'),
        ]:
            with self.subTest(change=label), self.assertRaisesRegex(ValueError, 'boundary|ambiguous'):
                openai.parse(broken, self.aliases)

    def test_meta_standard_only_tables_preserve_all_four_quotes_and_long_context_guard(self):
        legacy = (FIXTURES / 'provider-coverage-review/meta.md').read_text()
        current = (CURRENT / 'meta-pricing.md').read_text()
        expected = meta.parse(legacy, self.aliases).records
        actual = meta.parse(current, self.aliases).records
        self.assertEqual(len(expected), 4)
        self.assertCountEqual(actual, expected)

        # New unreviewed Muse Ember models stay native-only evidence.
        native, _ = normalize_inventory('meta', current, 'documentation')
        self.assertTrue(all(not r['comparison_eligible'] for r in native['records']))
        self.assertTrue(any('Muse Ember' in r['scope']['headings'] for r in native['records']))

        for label, broken in [
            ('changed denominator', current.replace('Standard mode (per 1M tokens)', 'Standard mode (per 1K tokens)')),
            ('unknown extra column', current.replace('| Usage        | Standard mode (per 1M tokens) |',
                                                     '| Usage        | Standard mode (per 1M tokens) | Express mode (per 1M tokens) |', 1)
                                            .replace('| :----------- | :---------------------------- |',
                                                     '| :----------- | :---------------------------- | :---------------------------- |', 1)
                                            .replace('| Input        | $4.00                         |',
                                                     '| Input        | $4.00                         | $8.00                         |', 1)),
            ('duplicate standard column', current.replace('| Usage        | Standard mode (per 1M tokens) |',
                                                          '| Standard mode (per 1M tokens) | Standard mode (per 1M tokens) |', 1)),
            ('spark binding changed', current.replace('in Standard mode.', 'in Batch mode.')),
            ('long-context guarantee narrowed off tracked models',
             current.replace('No long-context premium on Muse Wonder, Muse Spark, and Muse Ember 1.1',
                             'No long-context premium on Muse Ember 1.1')),
        ]:
            with self.subTest(change=label), self.assertRaises(ValueError):
                meta.parse(broken, self.aliases)

    def test_upstage_pro_list_price_promo_link_retains_quarantined_list_quotes(self):
        source = PUBLIC_SOURCES['upstage']
        earlier = coverage_payload('upstage')
        with patch.dict(POLICIES, {'upstage': {}}):
            expected = coverage_quotes('upstage', earlier, self.aliases)
            pro_body = (CURRENT / 'upstage-pro.md').read_text()
            responses = {doc['source_url']: doc['body'] for doc in earlier['documents']}
            responses.update({
                source.documents[2]: pro_body,
                source.documents[3]: (FIXTURES / 'issue-74/upstage-mini.md').read_text(),
                UPSTAGE_COMPATIBILITY: (FIXTURES / 'issue-74/upstage-chat.md').read_text(),
                UPSTAGE_VERSION_HISTORY: (FIXTURES / 'issues-69-70/upstage-history.md').read_text(),
            })
            with patch('providers.coverage_expansion.fetch_text', side_effect=responses.__getitem__), \
                    patch('providers.coverage_expansion.datetime') as clock:
                clock.now.return_value = datetime(2026, 12, 16)
                current = source.collect(self.aliases)
            self.assertIsNone(current.parse_error)
            self.assertCountEqual(current.records, expected)
            self.assertTrue(all(r['pricing_scope_unverified'] for r in current.records))

            capture = json.loads(current.source_payload)
            for label, mutate in [
                ('unexpected promo link host', lambda text: text.replace('https://www.upstage.ai/pricing/api', 'https://example.com/pricing/api')),
                ('unreviewed list-price prose', lambda text: text.replace('For any active promotional discounts', 'Subject to regional surcharges')),
                ('summary exceeds list price', lambda text: text.replace('$0.15/1M tokens (Input Token)', '$0.35/1M tokens (Input Token)')),
            ]:
                broken = json.loads(json.dumps(capture))
                for doc in broken['documents']:
                    if doc['source_url'] == source.documents[2]:
                        doc['body'] = mutate(doc['body'])
                with self.subTest(change=label), self.assertRaises(ValueError):
                    coverage_quotes('upstage', broken, self.aliases, as_of=date(2026, 12, 16))

    def test_snowflake_bare_table_6b_rows_use_availability_witness_and_preserve_ids_and_rates(self):
        collector = INVENTORY_PROVIDERS['snowflake']
        pdf = json.loads((CURRENT / 'snowflake-table.json').read_text())
        availability = (CURRENT / 'snowflake-model-availability.md').read_text()
        pricing_md = json.loads((FIXTURES / 'provider-comparisons/snowflake.json').read_text())['documents'][0]['body']
        legacy_pdf = json.loads((FIXTURES / 'issue-91/snowflake-table.json').read_text())

        def fake_fetch(url):
            if url == collector.SOURCE:
                return pricing_md
            if url == SNOWFLAKE_AVAILABILITY_URL:
                return availability
            raise AssertionError('Unexpected URL: ' + url)

        with patch('providers.expanded.fetch_text', side_effect=fake_fetch), \
                patch('providers.expanded._snowflake_pdf', return_value=pdf):
            collected = collector.collect(self.aliases)
        self.assertIsNone(collected.parse_error)
        self.assertIn(SNOWFLAKE_AVAILABILITY_URL, collected.source_urls)

        # Native inventory keeps only pricing.md and PDF pages, not the non-pricing availability witness.
        native, _ = normalize_inventory('snowflake', collected.source_payload, collected.source_kind)
        self.assertTrue(all(r['scope'].get('source_url') != SNOWFLAKE_AVAILABILITY_URL for r in native['records']))

        # Offering IDs, AI Credit amounts, unit, currency, region and tier match the legacy snapshot exactly.
        legacy_rows = expanded_quotes('snowflake', {'pdf_document': legacy_pdf}, self.aliases, collector.SOURCE)
        legacy_norm = {o['provider_model_id']: (o['id'], p['input_per_million'], p['output_per_million'],
                                                p['cache_read_per_million'], p['cache_write_per_million'],
                                                o['quote_unit'], p['currency'], o['region'], o['service_tier'])
                       for o, p in (normalize(r, self.aliases, TIME, 'a' * 64) for r in legacy_rows)}
        current_norm = {o['provider_model_id']: (o['id'], p['input_per_million'], p['output_per_million'],
                                                 p['cache_read_per_million'], p['cache_write_per_million'],
                                                 o['quote_unit'], p['currency'], o['region'], o['service_tier'])
                        for o, p in (normalize(r, self.aliases, TIME, 'a' * 64) for r in collected.records)}
        self.assertEqual(current_norm, legacy_norm)

        by_model = {r['provider_model_id']: r for r in collected.records}
        self.assertEqual(by_model['claude-opus-5-5']['variant'], 'standard')
        self.assertIn('GA in Cortex Inference', by_model['claude-opus-5-5']['pricing_notes'])
        self.assertNotIn('Preview Terms', by_model['claude-opus-5-5']['pricing_notes'])
        for preview_id in ('glm-5.3', 'kimi-k3'):
            self.assertEqual(by_model[preview_id]['variant'], 'preview')
            self.assertIn('Public Preview in Cortex Inference', by_model[preview_id]['pricing_notes'])
            self.assertIn('Preview Terms', by_model[preview_id]['pricing_notes'])

        # Legacy superscript-5 PDFs still parse without fetching model-availability.md.
        with patch('providers.expanded.fetch_text', side_effect=lambda url: pricing_md if url == collector.SOURCE else (_ for _ in ()).throw(AssertionError(url))), \
                patch('providers.expanded._snowflake_pdf', return_value=legacy_pdf):
            legacy_collected = collector.collect(self.aliases)
        self.assertIsNone(legacy_collected.parse_error)
        self.assertEqual({r['variant'] for r in legacy_collected.records}, {'preview'})
        self.assertNotIn(SNOWFLAKE_AVAILABILITY_URL, legacy_collected.source_urls)

        # Bare rows without the availability witness or with ambiguous/changed stages fail closed.
        with self.assertRaisesRegex(ValueError, 'model availability'):
            expanded_quotes('snowflake', {'pdf_document': pdf}, self.aliases, collector.SOURCE)

        base_payload = {'pdf_document': pdf, 'model_availability': {'source_url': SNOWFLAKE_AVAILABILITY_URL, 'body': availability}}
        opus_row = '<td>`claude-opus-5-5`</td>\n      <td>%cm%</td>\n      <td>%cm%</td>'
        kimi_row = '<td>`kimi-k3`</td>\n      <td>\\*</td>\n      <td>\\*</td>'
        for label, mutated in [
            ('wrong witness url', {'pdf_document': pdf, 'model_availability': {'source_url': 'https://example.com/avail.md', 'body': availability}}),
            ('changed legend', {'pdf_document': pdf, 'model_availability': {'source_url': SNOWFLAKE_AVAILABILITY_URL, 'body': availability.replace('%cm% GA.', '%cm% Beta.')}}),
            ('unavailable in cortex inference', {'pdf_document': pdf, 'model_availability': {'source_url': SNOWFLAKE_AVAILABILITY_URL, 'body': availability.replace(opus_row, '<td>`claude-opus-5-5`</td>\n      <td>%cm%</td>\n      <td></td>')}}),
            ('private preview', {'pdf_document': pdf, 'model_availability': {'source_url': SNOWFLAKE_AVAILABILITY_URL, 'body': availability.replace(kimi_row, '<td>`kimi-k3`</td>\n      <td>\\*</td>\n      <td>\\*\\*</td>')}}),
            ('legacy stage', {'pdf_document': pdf, 'model_availability': {'source_url': SNOWFLAKE_AVAILABILITY_URL, 'body': availability.replace(opus_row, '<td>`claude-opus-5-5`</td>\n      <td>%cm%</td>\n      <td>Legacy</td>')}}),
            ('missing model in availability', {'pdf_document': pdf, 'model_availability': {'source_url': SNOWFLAKE_AVAILABILITY_URL, 'body': availability.replace('`glm-5.3`', '`glm-5.9`')}}),
            ('missing cortex inference column', {'pdf_document': pdf, 'model_availability': {'source_url': SNOWFLAKE_AVAILABILITY_URL, 'body': availability.replace('<th>Cortex Inference</th>', '<th>Other Product</th>')}}),
            ('unreviewed footnote digit in pdf', {'pdf_document': json.loads(json.dumps(pdf).replace('claude-opus-5-5 ', 'claude-opus-5-56', 1)), 'model_availability': base_payload['model_availability']}),
            ('missing general preview clause in pdf', {'pdf_document': json.loads(re.sub(r'applies\s+to\s+Previews', 'applies to nothing', json.dumps(pdf))), 'model_availability': base_payload['model_availability']}),
        ]:
            with self.subTest(change=label), self.assertRaises(ValueError):
                expanded_quotes('snowflake', mutated, self.aliases, collector.SOURCE)


if __name__ == '__main__':
    unittest.main()
