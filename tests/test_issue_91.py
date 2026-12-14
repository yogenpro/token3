"""Regression tests for December collection issues (#72–#92)."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from providers import anthropic, openai
from providers.expanded import INVENTORY_PROVIDERS
from providers.policy import POLICIES, excluded_model_ids
from providers.reviewed_inventory import reviewed_quotes as expanded_quotes
from scripts.catalog_inventory import normalize_inventory
from scripts.collect import read_history, run
from scripts.normalize import catalog

FIXTURES = Path(__file__).parent / 'fixtures'
CURRENT = FIXTURES / 'issue-91'
OPENAI_EXCLUSIONS = {'gpt-5', 'gpt-5-mini', 'gpt-5-nano', 'gpt-5-pro', 'o3', 'o3-pro'}
QUOTE_FIELDS = ('provider_model_id', 'variant', 'min_input_tokens', 'max_input_tokens',
                'input_per_million', 'output_per_million', 'cache_read_per_million')


class CollectionIssue91Tests(unittest.TestCase):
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
        pdf = json.loads((CURRENT / 'snowflake-table.json').read_text())
        self.assertEqual(pdf['response_sha256'], manifest['snowflake-table.json']['response_sha256'])

    def test_alibaba_december_wording_and_global_siblings_preserve_all_seventeen_quotes(self):
        source = INVENTORY_PROVIDERS['alibaba'].SOURCE
        previous = (FIXTURES / 'issue-59/alibaba-singapore.md').read_text()
        current = (CURRENT / 'alibaba-singapore.md').read_text()

        def quotes(body):
            return expanded_quotes('alibaba', {'documents': [{'source_url': source, 'body': body}]},
                                   self.aliases, source)

        expected = quotes(previous)
        self.assertEqual(len(expected), 17)
        self.assertCountEqual(quotes(current), expected)

        # Global sibling rows stay native-only evidence and never enter reviewed quotes.
        payload = json.dumps({'format': 'token3.inventory-sources.v1', 'adapter': 'documents',
                              'documents': [{'source_url': source, 'body': current}]})
        native, _ = normalize_inventory('alibaba', payload, 'documentation')
        self.assertTrue(all(not row['comparison_eligible'] for row in native['records']))
        self.assertTrue(any('Global' in row['billing'].get('cells', []) and '\\$0.276' in row['billing'].get('cells', [])
                            for row in native['records']))
        self.assertTrue(any('Global' in row['billing'].get('cells', []) and '\\$0.113' in row['billing'].get('cells', [])
                            for row in native['records']))

        # Global cannot substitute for a missing International row; changed units/discounts/scopes fail closed.
        missing_intl = current.replace('International', 'Global', 2)
        for label, broken in [
            ('global substituting for international', missing_intl),
            ('unreviewed deployment scope', current.replace('Global', 'Chinese mainland', 1)),
            ('token multiplier changed', current.replace('K indicates 1,000', 'K indicates 1,024', 1)),
            ('discount rate changed', current.replace('limited-time 20% discount', 'limited-time 30% discount', 1)),
            ('served version changed', current.replace('qwen3.7-max-2026-05-20', 'qwen3.7-max-2026-06-20', 1)),
            ('glm tier wording changed', current.replace('No tiered pricing', 'Tiered pricing', 1)),
            ('flash mode changed', current.replace('Non-thinking and thinking modes', 'Thinking mode only')),
            ('billing link changed', current.replace('/en/model-studio/context-cache', '/en/model-studio/unreviewed', 1)),
        ]:
            self.assertNotEqual(broken, current, label)
            with self.subTest(change=label), self.assertRaises(ValueError):
                quotes(broken)

    def test_anthropic_mythos_link_update_preserves_all_sixteen_active_quotes(self):
        legacy = (FIXTURES / 'provider-coverage-review/anthropic.md').read_text()
        current = (CURRENT / 'anthropic.md').read_text()
        expected = anthropic.parse(legacy, self.aliases).records
        actual = anthropic.parse(current, self.aliases).records
        self.assertEqual(len(expected), 16)
        self.assertCountEqual(actual, expected)
        self.assertIn('Claude Mythos 5', {r['provider_model_id'] for r in actual})
        self.assertIn('claude-mythos-5-1', {r['provider_model_id'] for r in actual})

        mythos5 = next(line for line in current.splitlines() if line.startswith('| Claude Mythos 5 ('))
        duplicate = current.replace(mythos5, mythos5 + '\n' + mythos5.replace('/articles/', '/en/articles/'), 1)
        for label, broken in [
            ('unknown support link', current.replace('articles/14604842', 'articles/99999999')),
            ('duplicate mythos row', duplicate),
            ('missing required model', current.replace('| Claude Sonnet 4.6 ', '| Other Model ', 1)),
        ]:
            with self.subTest(change=label), self.assertRaises(ValueError):
                anthropic.parse(broken, self.aliases)

    def test_snowflake_split_cache_write_columns_preserve_all_three_ai_credit_quotes(self):
        source = INVENTORY_PROVIDERS['snowflake'].SOURCE
        pdf = json.loads((CURRENT / 'snowflake-table.json').read_text())
        baseline = json.loads((FIXTURES / 'issue-46/last-good-quotes.json').read_text())['snowflake']
        rows = expanded_quotes('snowflake', {'pdf_document': pdf}, self.aliases, source)
        self.assertEqual(sorted([[row[f] for f in QUOTE_FIELDS] for row in rows]), sorted(baseline))
        self.assertEqual({(r.get('quote_unit'), r['currency'], r['region'], r['source_url'],
                           r['service_tier'], r['cache_write_per_million']) for r in rows},
                         {('AI_CREDIT', None, 'native AI Credit schedule',
                           INVENTORY_PROVIDERS['snowflake'].pdf_url, 'standard', None)})

        notes_by_model = {r['provider_model_id']: r['pricing_notes'] for r in rows}
        self.assertIn('Cache-write amounts 2.5 (5-minute) and 4.00 (60-minute) AI Credits/1M are excluded from estimates.',
                      notes_by_model['claude-opus-5-5'])
        self.assertIn('Cache-write amount 1.05 AI Credits/1M is excluded from estimates; retention is unverified.',
                      notes_by_model['glm-5.3'])
        self.assertIn('Cache-write amount 1.875 AI Credits/1M is excluded from estimates; retention is unverified.',
                      notes_by_model['kimi-k3'])

        # Mixed 4-column/6-column continuation, changed TTL headers, or ambiguous cache-write cells fail closed.
        legacy_pdf = json.loads((FIXTURES / 'issue-46/snowflake-table.json').read_text())
        mixed_pdf = json.loads(json.dumps(pdf))
        mixed_pdf['pages'][2]['text'] = legacy_pdf['pages'][2]['text']
        with self.assertRaises(ValueError):
            expanded_quotes('snowflake', {'pdf_document': mixed_pdf}, self.aliases, source)

        p20 = pdf['pages'][1]['text']
        opus_line = next(line for line in p20.splitlines() if 'claude-opus-5-55' in line)
        glm_line = next(line for line in p20.splitlines() if 'glm-5.35' in line)
        for label, mutated_p20 in [
            ('changed credit unit', p20.replace('AI Credits per one million Tokens', 'Platform Credits per one million Tokens', 1)),
            ('changed TTL column', p20.replace('(60-minute)', '(30-minute)', 1)),
            ('both generic and TTL populated', p20.replace(opus_line, opus_line.replace(' - ', ' 2.5 ', 1), 1)),
            ('missing 60m TTL value', p20.replace(opus_line, opus_line.replace(' 4.00 ', ' - ', 1), 1)),
            ('all cache-write columns empty', p20.replace(glm_line, glm_line.replace(' 1.05 ', ' - ', 1), 1)),
        ]:
            broken = json.loads(json.dumps(pdf))
            broken['pages'][1]['text'] = mutated_p20
            with self.subTest(change=label), self.assertRaises(ValueError):
                expanded_quotes('snowflake', {'pdf_document': broken}, self.aliases, source)

    def test_openai_december_14_exclusions_are_exact_and_retain_historical_data(self):
        self.assertEqual(excluded_model_ids('openai'), OPENAI_EXCLUSIONS)
        deprecations = (CURRENT / 'openai-deprecations.md').read_text()
        for mid in OPENAI_EXCLUSIONS:
            self.assertIn(f'`{mid}`', deprecations)
            self.assertIn('Dec 11, 2026', deprecations)

        prior = (FIXTURES / 'provider-coverage-review/openai.md').read_text()
        current = (CURRENT / 'openai-pricing.md').read_text()

        # Without the December 14 operator exclusion, all six shut-down models fail collection.
        with patch.dict(POLICIES, {'openai': {}}):
            all_prior = openai.parse(prior, self.aliases).records
            with self.assertRaisesRegex(ValueError, 'gpt-5, gpt-5-mini, gpt-5-nano, gpt-5-pro, o3, o3-pro'):
                openai.parse(current, self.aliases)

        expected_remaining = [r for r in all_prior if r['provider_model_id'] not in OPENAI_EXCLUSIONS]
        self.assertEqual(len(all_prior) - len(expected_remaining), 6)
        self.assertEqual(len(expected_remaining), 33)

        actual = openai.parse(current, self.aliases).records
        self.assertEqual(len(actual), 33)
        self.assertEqual({r['provider_model_id'] for r in actual},
                         set(openai.TRACKED_IDS.values()) - OPENAI_EXCLUSIONS)
        self.assertTrue(OPENAI_EXCLUSIONS.isdisjoint({r['provider_model_id'] for r in actual}))

        # Reappearance of any excluded ID does not resume its reviewed quote automatically.
        reappeared = openai.parse(prior, self.aliases).records
        self.assertCountEqual(reappeared, expected_remaining)

        # Native inventory still records every model present in the fetched source as comparison-ineligible.
        native, _ = normalize_inventory('openai', prior, 'documentation')
        self.assertTrue(all(not r['comparison_eligible'] for r in native['records']))
        self.assertTrue(any(r['billing'].get('cells', [''])[0] == 'gpt-5' for r in native['records']))

        # Removing any remaining required OpenAI model still fails closed.
        for mid in ('gpt-5.1', 'gpt-5.4-mini', 'gpt-4o'):
            row = next(line for line in current.splitlines() if line.startswith(f'| {mid} |'))
            with self.subTest(missing=mid), self.assertRaisesRegex(ValueError, mid):
                openai.parse(current.replace(row + '\n', ''), self.aliases)

        # Full collector run retains original offerings, latest prices, history, and availability flags.
        source_data = FIXTURES.parent.parent / 'data'
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('offerings.json', 'latest_prices.json', 'price_history.csv', 'changes.json'):
                (root / name).write_bytes((source_data / name).read_bytes())
            before = json.loads((root / 'offerings.json').read_text())
            retained = [row for row in before if row['provider'] == 'openai'
                        and row['provider_model_id'] in OPENAI_EXCLUSIONS]
            self.assertEqual({row['provider_model_id'] for row in retained}, OPENAI_EXCLUSIONS)
            ids = {row['id'] for row in retained}
            old_prices = json.loads((root / 'latest_prices.json').read_text())
            old_history = read_history(root / 'price_history.csv')
            with patch('providers.openai.fetch_text', return_value=current):
                self.assertEqual(run(root, ['openai'], strict=True), 0)
            after = json.loads((root / 'offerings.json').read_text())
            self.assertEqual([row for row in after if row['id'] in ids], retained)
            prices = json.loads((root / 'latest_prices.json').read_text())
            self.assertEqual([row for row in prices if row['offering_id'] in ids],
                             [row for row in old_prices if row['offering_id'] in ids])
            self.assertEqual(read_history(root / 'price_history.csv')[:len(old_history)], old_history)


if __name__ == '__main__':
    unittest.main()
