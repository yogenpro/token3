"""Regression tests for December 30 Snowflake Consumption Table PDF layout changes (issue #130)."""
import copy
import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import patch

from providers.comparison_expansion import SNOWFLAKE_MODEL_AVAILABILITY
from providers.expanded import INVENTORY_PROVIDERS
from providers.reviewed_inventory import reviewed_quotes as expanded_quotes
from scripts.catalog_inventory import normalize_inventory
from scripts.normalize import catalog, normalize

FIXTURES = Path(__file__).parent / 'fixtures'
CURRENT = FIXTURES / 'issue-130'
TIME = '2026-12-30T00:00:00Z'  # Fixture timestamp only, never a production observation.


class Issue130SnowflakeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.aliases = catalog()

    def test_public_capture_provenance(self):
        manifest = json.loads((CURRENT / 'manifest.json').read_text())
        for filename, info in manifest['sources'].items():
            raw = (CURRENT / filename).read_bytes()
            with self.subTest(filename=filename):
                self.assertEqual(len(raw), info['excerpt_bytes'])
                self.assertEqual(hashlib.sha256(raw).hexdigest(), info['excerpt_sha256'])
                self.assertLess(len(raw), 128 * 1024)
                self.assertRegex(info['response_sha256'], r'^[a-f0-9]{64}$')
        pdf = json.loads((CURRENT / 'snowflake-table.json').read_text())
        self.assertEqual(pdf['response_sha256'], manifest['sources']['snowflake-table.json']['response_sha256'])
        self.assertIn('Effective: December 29, 2026', pdf['pages'][0]['text'])

    def test_snowflake_inline_top_header_and_split_previews_clause_preserve_exact_quotes(self):
        collector = INVENTORY_PROVIDERS['snowflake']
        pdf = json.loads((CURRENT / 'snowflake-table.json').read_text())
        availability = (CURRENT / 'snowflake-model-availability.md').read_text()
        pricing_md = json.loads((FIXTURES / 'provider-comparisons/snowflake.json').read_text())['documents'][0]['body']

        dec16_pdf = json.loads((FIXTURES / 'issues-96-99/snowflake-table.json').read_text())
        dec16_avail = (FIXTURES / 'issues-96-99/snowflake-model-availability.md').read_text()
        baseline_rows = expanded_quotes(
            'snowflake',
            {'pdf_document': dec16_pdf, 'model_availability': {'source_url': SNOWFLAKE_MODEL_AVAILABILITY, 'body': dec16_avail}},
            self.aliases,
            collector.SOURCE,
        )

        def fake_fetch(url):
            if url == collector.SOURCE:
                return pricing_md
            if url == SNOWFLAKE_MODEL_AVAILABILITY:
                return availability
            raise AssertionError('Unexpected URL: ' + url)

        with patch('providers.expanded.fetch_text', side_effect=fake_fetch), \
                patch('providers.expanded._snowflake_pdf', return_value=pdf):
            collected = collector.collect(self.aliases)

        self.assertIsNone(collected.parse_error)
        self.assertIn(SNOWFLAKE_MODEL_AVAILABILITY, collected.source_urls)

        norm = lambda rows: {
            o['provider_model_id']: (
                o['id'], p['input_per_million'], p['output_per_million'],
                p['cache_read_per_million'], p['cache_write_per_million'],
                o['quote_unit'], p['currency'], o['region'], o['service_tier'],
                o['variant'],
            )
            for o, p in (normalize(r, self.aliases, TIME, 'a' * 64) for r in rows)
        }
        self.assertEqual(norm(collected.records), norm(baseline_rows))
        by_model = {r['provider_model_id']: r for r in collected.records}
        baseline_by_model = {r['provider_model_id']: r for r in baseline_rows}
        self.assertIn(
            'Cache-write amounts 2.50 (5-minute) and 4.00 (60-minute) AI Credits/1M are excluded from estimates.',
            by_model['claude-opus-5-5']['pricing_notes'],
        )
        for mid in ('glm-5.3', 'kimi-k3'):
            self.assertEqual(by_model[mid]['pricing_notes'], baseline_by_model[mid]['pricing_notes'])

        native, _ = normalize_inventory('snowflake', collected.source_payload, collected.source_kind)
        self.assertTrue(native['records'])
        self.assertTrue(all(r['comparison_eligible'] is False for r in native['records']))
        self.assertTrue(all(r['scope'].get('source_url') != SNOWFLAKE_MODEL_AVAILABILITY for r in native['records']))

    def test_snowflake_inline_top_header_and_split_previews_still_fail_closed(self):
        source = INVENTORY_PROVIDERS['snowflake'].SOURCE
        pdf = json.loads((CURRENT / 'snowflake-table.json').read_text())
        availability = (CURRENT / 'snowflake-model-availability.md').read_text()
        base_payload = {
            'pdf_document': pdf,
            'model_availability': {'source_url': SNOWFLAKE_MODEL_AVAILABILITY, 'body': availability},
        }
        legacy_pdf = json.loads((FIXTURES / 'issue-46/snowflake-table.json').read_text())

        def mutate_page(page_num, transform):
            mutated = copy.deepcopy(base_payload)
            for page in mutated['pdf_document']['pages']:
                if page['page'] == page_num:
                    page['text'] = transform(page['text'])
                    return mutated
            raise AssertionError(f'Missing page {page_num}')

        # 1. Mixed 4-column legacy continuation page with 6-column inline-top page must fail closed.
        mixed = mutate_page(21, lambda _: legacy_pdf['pages'][2]['text'])
        with self.assertRaises(ValueError):
            expanded_quotes('snowflake', mixed, self.aliases, source)

        # 2. Misaligned, reordered, renamed TTL columns, changed credit unit, or broken Previews clause fail closed.
        cases = [
            ('5-minute shifted left under first Cache Write', 20,
             lambda t: t.replace('                         (5-minute)', '  (5-minute)                       ', 1)),
            ('60-minute shifted right under Cache Read', 20,
             lambda t: t.replace('(60-minute)', '                      (60-minute)', 1)),
            ('swapped TTL subheaders', 20,
             lambda t: t.replace('(5-minute)', '__TMP__', 1).replace('(60-minute)', '(5-minute)', 1).replace('__TMP__', '(60-minute)', 1)),
            ('changed TTL header', 20,
             lambda t: t.replace('(60-minute)', '(30-minute)', 1)),
            ('changed credit unit on page 20', 20,
             lambda t: t.replace('AI Credits per one million Tokens', 'Platform Credits per one million Tokens', 1)),
            ('altered Previews continuation text', 27,
             lambda t: t.replace('Previews may be subject to different pricing', 'Previews use standard pricing', 1)),
            ('non-footnote body inserted after provided that', 26,
             lambda t: t.replace('provided     that\n', 'provided     that\nAdditional unreviewed clause applies here.\n', 1)),
        ]
        for label, page_num, transform in cases:
            mutated = mutate_page(page_num, transform)
            self.assertNotEqual(mutated, base_payload, f'Mutation was a no-op: {label}')
            with self.subTest(case=label), self.assertRaises(ValueError):
                expanded_quotes('snowflake', mutated, self.aliases, source)

        # 3. Non-consecutive page gap between page 26 and page 27 must fail closed.
        gapped = copy.deepcopy(base_payload)
        gapped['pdf_document']['pages'].insert(4, {'page': 27, 'text': 'Unrelated intermediate page.\n27\n'})
        gapped['pdf_document']['pages'][5]['page'] = 28
        with self.assertRaisesRegex(ValueError, 'general Previews clause'):
            expanded_quotes('snowflake', gapped, self.aliases, source)


if __name__ == '__main__':
    unittest.main()
