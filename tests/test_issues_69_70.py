"""Regression tests for the two latest strict collection failures."""
import hashlib
import json
import re
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest.mock import patch

from providers import anthropic, gemini, mistral
from providers.coverage_expansion import PUBLIC_SOURCES
from providers.coverage_quotes import UPSTAGE_COMPATIBILITY, UPSTAGE_VERSION_HISTORY, reviewed_quotes
from providers.expanded import INVENTORY_PROVIDERS
from providers.policy import POLICIES, excluded_model_ids
from providers.reviewed_inventory import reviewed_quotes as expanded_quotes
from scripts.catalog_inventory import normalize_inventory
from scripts.normalize import catalog
from test_coverage_expansion import payload

FIXTURES = Path(__file__).parent / 'fixtures'
CURRENT = FIXTURES / 'issues-69-70'


class CollectionIssues69And70Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.aliases = catalog()

    def test_public_excerpts_match_manifest(self):
        for filename, entry in json.loads((CURRENT / 'manifest.json').read_text()).items():
            excerpt = (CURRENT / filename).read_bytes()
            with self.subTest(filename=filename):
                self.assertEqual(len(excerpt), entry['excerpt_bytes'])
                self.assertEqual(hashlib.sha256(excerpt).hexdigest(), entry['excerpt_sha256'])

    def test_alibaba_shared_mode_keeps_all_paid_singapore_quotes(self):
        previous = (FIXTURES / 'issue-59/alibaba-singapore.md').read_text()
        tables = re.findall(r'<table\b.*?</table>', previous, re.S)
        old, = [table for table in tables if 'qwen3.5-flash' in table]
        flash = (CURRENT / 'alibaba-flash.html').read_text()
        current = previous.replace(old, flash)
        source = INVENTORY_PROVIDERS['alibaba'].SOURCE

        def quotes(body):
            return expanded_quotes('alibaba', {'documents': [{'body': body}]}, self.aliases, source)

        expected = quotes(previous)
        self.assertEqual(len(expected), 17)
        self.assertCountEqual(quotes(current), expected)
        changed_mode = flash.replace('Non-thinking and thinking modes', 'Thinking mode only')
        with self.assertRaisesRegex(ValueError, 'Qwen Flash deployment/mode/prompt scope changed'):
            quotes(previous.replace(old, changed_mode))

    def test_anthropic_direct_retirement_does_not_refresh_old_rates(self):
        original = (FIXTURES / 'provider-coverage-review/anthropic.md').read_text()
        retired = original.replace('Claude Sonnet 4.5 ', 'Claude Sonnet 4.5 (retired) ', 1)
        with patch.dict(POLICIES, {'anthropic': {}}):
            all_quotes = anthropic.parse(original, self.aliases).records
            with self.assertRaisesRegex(ValueError, 'Claude Sonnet 4.5'):
                anthropic.parse(retired, self.aliases)
        expected = [q for q in all_quotes if q['provider_model_id'] != 'Claude Sonnet 4.5']
        self.assertEqual(excluded_model_ids('anthropic'), {'Claude Sonnet 4.5'})
        self.assertEqual(len(all_quotes) - len(expected), 1)
        self.assertEqual(anthropic.parse(retired, self.aliases).records, expected)
        self.assertEqual(anthropic.parse(original, self.aliases).records, expected)
        with self.assertRaisesRegex(ValueError, 'claude-sonnet-4-6'):
            anthropic.parse(retired.replace('| Claude Sonnet 4.6 ', '| Another model ', 1), self.aliases)

    def test_gemini_drops_exact_rerouted_ids_and_still_requires_flash_lite(self):
        original = (FIXTURES / 'provider-coverage-review/gemini.md').read_text()
        retired = re.sub(r'^## Gemini 2\.5 (Pro|Flash)  .*?(?=^## )', '', original, flags=re.M | re.S)
        as_of = date(2026, 12, 1)
        with patch.dict(POLICIES, {'gemini': {}}):
            all_quotes = gemini.parse(original, self.aliases, as_of).records
            with self.assertRaisesRegex(ValueError, 'Gemini 2.5 Pro'):
                gemini.parse(retired, self.aliases, as_of)
        excluded = {'gemini-2.5-pro', 'gemini-2.5-flash', 'gemini-4-argon'}
        self.assertEqual(excluded_model_ids('gemini'), excluded)
        expected = [q for q in all_quotes if q['provider_model_id'] not in excluded]
        self.assertEqual(len(all_quotes) - len(expected), 4)
        self.assertEqual(gemini.parse(retired, self.aliases, as_of).records, expected)
        self.assertEqual(gemini.parse(original, self.aliases, as_of).records, expected)
        with self.assertRaisesRegex(ValueError, 'Gemini 2.5 Flash-Lite'):
            gemini.parse(retired.replace('## Gemini 2.5 Flash-Lite ', '## Other ', 1), self.aliases, as_of)

    def test_mistral_keeps_other_standard_quotes_and_validates_new_cache_direction(self):
        previous = (FIXTURES / 'issue-62/mistral.html').read_text()
        cache_direction = r'\"direction\":\"input\",\"priceUsd\":0.07,'
        self.assertIn(cache_direction, previous)
        current = re.sub(r'(<h2\b[^>]*>Code models</h2>).*?</table>', r'\1<table></table>',
                         previous, count=1, flags=re.S)
        current = current.replace(cache_direction, cache_direction.replace('input', 'inputCached'))
        with patch.dict(POLICIES, {'mistral': {}}):
            all_quotes = mistral.parse_html(previous, self.aliases).records
            with self.assertRaisesRegex(ValueError, 'currency/tier'):
                mistral.parse_html(current, self.aliases)
        self.assertEqual(excluded_model_ids('mistral'), {'codestral-2508'})
        expected = [q for q in all_quotes if q['provider_model_id'] != 'codestral-2508']
        self.assertEqual(len(expected), 5)
        self.assertCountEqual(mistral.parse_html(current, self.aliases).records, expected)
        self.assertCountEqual(mistral.parse_html(previous, self.aliases).records, expected)
        for body in (
            current.replace(r'\"inputCached\"', r'\"cacheWrite\"', 1),
            current.replace('mistral-large-4', 'unreviewed-large', 1),
        ):
            with self.subTest(size=len(body)), self.assertRaises(ValueError):
                mistral.parse_html(body, self.aliases)

    def test_upstage_uses_pinned_snapshot_history_without_importing_the_document(self):
        source = PUBLIC_SOURCES['upstage']
        previous = payload('upstage')
        with patch.dict(POLICIES, {'upstage': {}}):
            expected = reviewed_quotes('upstage', previous, self.aliases)
            responses = {d['source_url']: d['body'] for d in previous['documents']}
            responses.update({
                source.documents[2]: (FIXTURES / 'issue-59/upstage-pro.md').read_text(),
                source.documents[3]: (FIXTURES / 'issue-59/upstage-mini.md').read_text(),
                UPSTAGE_COMPATIBILITY: (CURRENT / 'upstage-chat.md').read_text(),
                UPSTAGE_VERSION_HISTORY: (CURRENT / 'upstage-history.md').read_text(),
            })
            with patch('providers.coverage_expansion.fetch_text', side_effect=responses.__getitem__), \
                    patch('providers.coverage_expansion.datetime') as clock:
                clock.now.return_value = datetime(2026, 12, 3)
                current = source.collect(self.aliases)
                clock.now.return_value = datetime(2026, 12, 30)
                sunset = source.collect(self.aliases)
            self.assertIsNone(current.parse_error)
            self.assertCountEqual(current.records, expected)
            self.assertTrue(all(row['pricing_scope_unverified'] for row in current.records))
            self.assertIn(UPSTAGE_VERSION_HISTORY, current.source_urls)
            self.assertIn('announced sunset', sunset.parse_error)
            self.assertEqual(sunset.records, [])
            native, _ = normalize_inventory('upstage', current.source_payload, current.source_kind)
            self.assertTrue(all(r['scope'].get('source_url') != UPSTAGE_VERSION_HISTORY for r in native['records']))
            capture = json.loads(current.source_payload)
            history = capture.pop('version_history')
            with self.assertRaisesRegex(ValueError, 'official version history witness'):
                reviewed_quotes('upstage', capture, self.aliases, as_of=date(2026, 12, 3))
            capture['version_history'] = dict(history, body=history['body'].replace('solar-mini4-260922', 'solar-mini4'))
            with self.assertRaisesRegex(ValueError, 'snapshot compatibility or sunset changed'):
                reviewed_quotes('upstage', capture, self.aliases, as_of=date(2026, 12, 3))

    def test_nebius_catalog_error_remains_a_failure(self):
        source = INVENTORY_PROVIDERS['nebius']
        capture = json.loads((FIXTURES / 'provider-comparisons/nebius.json').read_text())
        for row in capture['catalog']:
            if any(f['model_id'] == 'deepseek-ai/DeepSeek-V4-Pro-0813' for f in row['flavors']):
                row['status'] = 'error'
                break
        else:
            self.fail('Missing reviewed Nebius flavor')
        self.assertEqual(excluded_model_ids('nebius'), set())
        with patch('providers.expanded.fetch_text', return_value=json.dumps(capture['catalog'])):
            result = source.collect(self.aliases)
        self.assertIn('Reviewed Nebius model is not active', result.parse_error)
        self.assertEqual(result.records, [])
