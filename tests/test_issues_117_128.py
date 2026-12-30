"""Regression tests for December 24-30 collection failures (issues #117-#128)."""
import copy
import hashlib
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from providers.coverage_expansion import PUBLIC_SOURCES
from providers.coverage_quotes import UPSTAGE_COMPATIBILITY, UPSTAGE_VERSION_HISTORY
from providers.expanded import INVENTORY_PROVIDERS
from providers.policy import POLICIES, excluded_model_ids
from providers.reviewed_inventory import vercel_quotes
from scripts.catalog_inventory import normalize_inventory
from scripts.collect import read_history, run
from scripts.normalize import ROOT, catalog
from test_coverage_expansion import payload as coverage_payload

FIXTURES = Path(__file__).parent / 'fixtures'
CAPTURES = FIXTURES / 'issues-117-128'
PRIOR_VERCEL_EXCLUSIONS = [
    'nvidia/nemotron-3-nano-30b-a3b',
    'inception/mercury-2',
    'inception/mercury-2.5',
    'minimax/minimax-m2',
    'minimax/minimax-m2.7',
]
NEW_VERCEL_EXCLUDED = ['inception/mercury-3', 'moonshotai/kimi-k2.7-code']
VERCEL_EXCLUSIONS = set(PRIOR_VERCEL_EXCLUSIONS) | set(NEW_VERCEL_EXCLUDED)
VERCEL_SOURCE = INVENTORY_PROVIDERS['vercel'].SOURCE
UPSTAGE_EXCLUDED = 'solar-mini4-260922'


def upstage_responses():
    source = PUBLIC_SOURCES['upstage']
    earlier = coverage_payload('upstage')
    responses = {doc['source_url']: doc['body'] for doc in earlier['documents']}
    responses.update({
        source.documents[1]: (CAPTURES / 'upstage-models.md').read_text(),
        source.documents[2]: (FIXTURES / 'issues-96-99/upstage-pro.md').read_text(),
        source.documents[3]: (FIXTURES / 'issue-74/upstage-mini.md').read_text(),
        UPSTAGE_COMPATIBILITY: (FIXTURES / 'issue-74/upstage-chat.md').read_text(),
        UPSTAGE_VERSION_HISTORY: (CAPTURES / 'upstage-history.md').read_text(),
    })
    return responses


class CollectionIssues117Through128Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.aliases = catalog()
        cls.vercel_bindings = cls.aliases.for_provider('vercel')

    def test_public_capture_provenance_and_official_evidence(self):
        manifest = json.loads((CAPTURES / 'manifest.json').read_text())
        for filename, info in manifest['sources'].items():
            raw = (CAPTURES / filename).read_bytes()
            with self.subTest(filename=filename):
                self.assertEqual(len(raw), info['excerpt_bytes'])
                self.assertEqual(hashlib.sha256(raw).hexdigest(), info['excerpt_sha256'])
                self.assertLess(len(raw), 128 * 1024)
                self.assertRegex(info['parent_sha256'], r'^[a-f0-9]{64}$')
                self.assertGreaterEqual(info['parent_bytes'], info['excerpt_bytes'])
        auto_page = (CAPTURES / 'vercel-auto.md').read_text()
        self.assertIn('vercel/auto', auto_page)
        self.assertIn('You pay for the model that answers', auto_page)
        kimi_page = (CAPTURES / 'vercel-kimi-k2.7-code.md').read_text()
        self.assertIn('moonshotai/kimi-k2.7-code', kimi_page)
        history = (CAPTURES / 'upstage-history.md').read_text()
        self.assertIn('December 30, 2026 (KST)', history)
        self.assertIn(UPSTAGE_EXCLUDED, history)
        models_dir = (CAPTURES / 'upstage-models.md').read_text()
        self.assertIn('Solar Pro 4', models_dir)
        self.assertIn('Solar Mini 4.5', models_dir)
        self.assertNotIn('[Solar Mini 4]', models_dir)

        payload = json.loads((CAPTURES / 'vercel-reviewed.json').read_text())
        rows = payload['catalog']['data']
        auto = next(row for row in rows if row['id'] == 'vercel/auto')
        self.assertEqual(auto['kind'], 'router')
        self.assertNotIn('pricing', auto)
        present = {row['id'] for row in rows}
        self.assertEqual(set(self.vercel_bindings) - present, VERCEL_EXCLUSIONS)

    def test_vercel_router_entry_normalizes_unpriced_and_non_routers_still_fail_closed(self):
        payload = json.loads((CAPTURES / 'vercel-reviewed.json').read_text())
        native, _ = normalize_inventory('vercel', json.dumps(payload), 'api')
        self.assertEqual(len(native['records']), len(payload['catalog']['data']))
        self.assertTrue(all(row['comparison_eligible'] is False for row in native['records']))

        auto = next(row for row in native['records'] if row['native_id'] == 'vercel/auto')
        self.assertEqual(auto['rates'], [])
        self.assertEqual(auto['billing']['rules'], None)
        self.assertIsNone(auto['billing']['currency'])
        self.assertEqual(auto['billing']['state'], 'source_native_or_unpriced')
        self.assertEqual(auto['metadata']['kind'], 'router')
        self.assertEqual(auto['metadata']['models'], [
            'google/gemini-4-neon', 'openai/gpt-6.2-sol', 'google/gemini-helium',
        ])

        # Existing non-router Vercel entries retain their original native schema.
        priced = next(row for row in native['records'] if row['native_id'] == 'moonshotai/kimi-k3')
        self.assertEqual(priced['billing']['currency'], 'USD')
        self.assertNotIn('kind', priced['metadata'])
        self.assertTrue(priced['rates'])

        # Non-router rows, malformed router pricing, missing target models, and OpenRouter remain fail-closed.
        rows = payload['catalog']['data']
        auto_idx = next(i for i, row in enumerate(rows) if row['id'] == 'vercel/auto')
        priced_idx = next(i for i, row in enumerate(rows) if row['id'] != 'vercel/auto')
        non_router_missing = copy.deepcopy(payload)
        non_router_missing['catalog']['data'][priced_idx].pop('pricing')
        non_router_null = copy.deepcopy(payload)
        non_router_null['catalog']['data'][priced_idx]['pricing'] = None
        router_bad_pricing = copy.deepcopy(payload)
        router_bad_pricing['catalog']['data'][auto_idx]['pricing'] = ['invalid']
        router_missing_models = copy.deepcopy(payload)
        router_missing_models['catalog']['data'][auto_idx].pop('models')
        router_empty_models = copy.deepcopy(payload)
        router_empty_models['catalog']['data'][auto_idx]['models'] = []
        router_bad_models = copy.deepcopy(payload)
        router_bad_models['catalog']['data'][auto_idx]['models'] = [123]
        for label, broken in [
            ('non-router missing pricing', non_router_missing),
            ('non-router null pricing', non_router_null),
            ('router malformed pricing', router_bad_pricing),
            ('router missing models', router_missing_models),
            ('router empty models', router_empty_models),
            ('router non-string models', router_bad_models),
        ]:
            with self.subTest(case=label), self.assertRaises(ValueError):
                normalize_inventory('vercel', json.dumps(broken), 'api')

        openrouter_router = {
            'format': 'token3.inventory-sources.v1',
            'adapter': 'openrouter',
            'scope_note': 'test',
            'catalog': {'data': [copy.deepcopy(rows[auto_idx])]},
        }
        with self.assertRaises(ValueError):
            normalize_inventory('openrouter', json.dumps(openrouter_router), 'api')

        # Reviewed Vercel quotes still fail closed if a reviewed entry drops pricing or becomes a router.
        for label, mutate in [
            ('reviewed missing pricing', lambda row: row.pop('pricing')),
            ('reviewed router kind', lambda row: row.update(kind='router')),
        ]:
            broken = copy.deepcopy(payload)
            target = next(row for row in broken['catalog']['data'] if row['id'] == 'moonshotai/kimi-k3')
            mutate(target)
            with self.subTest(case=label), self.assertRaises(ValueError):
                vercel_quotes(broken, self.vercel_bindings, VERCEL_SOURCE)

    def test_vercel_december_30_exclusions_are_exact_and_preserve_remaining_bindings(self):
        self.assertEqual(excluded_model_ids('vercel'), VERCEL_EXCLUSIONS)
        payload = json.loads((CAPTURES / 'vercel-reviewed.json').read_text())

        with patch.dict(POLICIES, {'vercel': dict(POLICIES['vercel'], excluded_model_ids=PRIOR_VERCEL_EXCLUSIONS)}):
            with self.assertRaisesRegex(
                ValueError,
                r'Tracked model.*missing.*inception/mercury-3.*moonshotai/kimi-k2\.7-code',
            ):
                vercel_quotes(payload, self.vercel_bindings, VERCEL_SOURCE)

        remaining = {k: v for k, v in self.vercel_bindings.items() if k not in VERCEL_EXCLUSIONS}
        with patch.dict('providers.policy.POLICIES', {}, clear=True):
            expected = vercel_quotes(payload, remaining, VERCEL_SOURCE)
        actual = vercel_quotes(payload, self.vercel_bindings, VERCEL_SOURCE)
        self.assertEqual(actual, expected)
        self.assertEqual({r['provider_model_id'] for r in actual}, set(remaining))
        for mid in NEW_VERCEL_EXCLUDED:
            self.assertNotIn(mid, {r['provider_model_id'] for r in actual})

        # Reappearance in the API does not resume excluded quotes, while native inventory retains them.
        dec22 = json.loads((FIXTURES / 'issues-106-111/vercel-reviewed.json').read_text())['catalog']['data']
        restored = [row for row in dec22 if row['id'] in NEW_VERCEL_EXCLUDED]
        self.assertEqual({row['id'] for row in restored}, set(NEW_VERCEL_EXCLUDED))
        with_restored = {'data': payload['catalog']['data'] + restored}
        with patch('providers.expanded.fetch_text', return_value=json.dumps(with_restored)):
            result = INVENTORY_PROVIDERS['vercel'].collect(self.aliases)
        self.assertIsNone(result.parse_error)
        self.assertFalse(result.authoritative_catalog)
        self.assertEqual(result.records, actual)
        native, _ = normalize_inventory('vercel', result.source_payload, result.source_kind)
        native_ids = {row['native_id'] for row in native['records']}
        self.assertIn('vercel/auto', native_ids)
        for mid in NEW_VERCEL_EXCLUDED:
            self.assertIn(mid, native_ids)
        self.assertTrue(all(row['comparison_eligible'] is False for row in native['records']))

        # Other Moonshot/MiniMax/Vercel bindings remain mandatory.
        for mid in ('moonshotai/kimi-k2.5', 'moonshotai/kimi-k3', 'moonshotai/kimi-k3.1-pro', 'minimax/minimax-m3'):
            without = {'catalog': {'data': [row for row in payload['catalog']['data'] if row['id'] != mid]}}
            with self.subTest(mid=mid), self.assertRaisesRegex(ValueError, 'Tracked model.*missing.*' + mid):
                vercel_quotes(without, self.vercel_bindings, VERCEL_SOURCE)

    def test_upstage_december_30_mini_sunset_exclusion_keeps_pro_quarantined_and_strict(self):
        self.assertEqual(excluded_model_ids('upstage'), {UPSTAGE_EXCLUDED})
        source = PUBLIC_SOURCES['upstage']
        responses = upstage_responses()

        # Without the December 30 exclusion, the December 30 KST sunset guard still fails closed.
        with patch.dict(POLICIES, {'upstage': {}}), \
                patch('providers.coverage_expansion.fetch_text', side_effect=responses.__getitem__), \
                patch('providers.coverage_expansion.datetime') as clock:
            clock.now.return_value = datetime(2026, 12, 30)
            without_policy = source.collect(self.aliases)
        self.assertIn('announced sunset', without_policy.parse_error)
        self.assertEqual(without_policy.records, [])

        # With exact solar-mini4-260922 excluded, solar-pro4-260806 remains required and quarantined.
        with patch('providers.coverage_expansion.fetch_text', side_effect=responses.__getitem__), \
                patch('providers.coverage_expansion.datetime') as clock:
            clock.now.return_value = datetime(2026, 12, 30)
            current = source.collect(self.aliases)
        self.assertIsNone(current.parse_error)
        self.assertFalse(current.authoritative_catalog)
        self.assertEqual([r['provider_model_id'] for r in current.records], ['solar-pro4-260806'])
        pro = current.records[0]
        self.assertEqual((pro['input_per_million'], pro['output_per_million'], pro['cache_read_per_million']),
                         (0.3, 1.2, 0.06))
        self.assertTrue(pro['pricing_scope_unverified'])
        self.assertNotIn(UPSTAGE_VERSION_HISTORY, current.source_urls)
        native, _ = normalize_inventory('upstage', current.source_payload, current.source_kind)
        self.assertTrue(native['records'])
        self.assertTrue(all(row['comparison_eligible'] is False for row in native['records']))

        # Breaking Solar Pro 4's version or compatibility witness still fails closed.
        broken_pro = dict(responses)
        broken_pro[source.documents[2]] = broken_pro[source.documents[2]].replace(
            '### solar-pro-4-260806 (Alias: solar-pro-4)', '### solar-pro-4-261230 (Alias: solar-pro-4)',
        )
        with patch('providers.coverage_expansion.fetch_text', side_effect=broken_pro.__getitem__), \
                patch('providers.coverage_expansion.datetime') as clock:
            clock.now.return_value = datetime(2026, 12, 30)
            failed = source.collect(self.aliases)
        self.assertIn('version/alias binding changed', failed.parse_error)
        self.assertEqual(failed.records, [])

    def test_collection_retains_excluded_vercel_and_upstage_prices_history_and_availability(self):
        vercel_catalog = json.loads((CAPTURES / 'vercel-reviewed.json').read_text())['catalog']
        upstage_docs = upstage_responses()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            names = ('models.json', 'offerings.json', 'latest_prices.json',
                     'price_history.csv', 'price_history.json', 'changes.json', 'status.json')
            for name in names:
                (root / name).write_bytes((ROOT / 'data' / name).read_bytes())
            before = {name: json.loads((root / name).read_text()) for name in names if name.endswith('.json')}
            retained = [
                row for row in before['offerings.json']
                if (row['provider'] == 'vercel' and row['provider_model_id'] in NEW_VERCEL_EXCLUDED)
                or (row['provider'] == 'upstage' and row['provider_model_id'] == UPSTAGE_EXCLUDED)
            ]
            self.assertEqual(len(retained), 3)
            ids = {row['id'] for row in retained}
            old_history = read_history(root / 'price_history.csv')
            with patch('providers.expanded.fetch_text', return_value=json.dumps(vercel_catalog)), \
                    patch('providers.coverage_expansion.fetch_text', side_effect=upstage_docs.__getitem__), \
                    patch('providers.coverage_expansion.datetime') as clock:
                clock.now.return_value = datetime(2026, 12, 30)
                self.assertEqual(run(root, ['vercel', 'upstage'], strict=True), 0)
            after_offerings = json.loads((root / 'offerings.json').read_text())
            self.assertEqual([row for row in after_offerings if row['id'] in ids], retained)
            after_prices = json.loads((root / 'latest_prices.json').read_text())
            self.assertEqual([row for row in after_prices if row['offering_id'] in ids],
                             [row for row in before['latest_prices.json'] if row['offering_id'] in ids])
            self.assertEqual(read_history(root / 'price_history.csv')[:len(old_history)], old_history)
            after_changes = json.loads((root / 'changes.json').read_text())
            self.assertEqual([row for row in after_changes if row['offering_id'] in ids],
                             [row for row in before['changes.json'] if row['offering_id'] in ids])
            status_by_id = {p['id']: p for p in json.loads((root / 'status.json').read_text())['providers']}
            self.assertEqual(status_by_id['vercel']['state'], 'ok')
            self.assertEqual(status_by_id['upstage']['state'], 'ok')

        # An unrelated missing active Vercel binding still fails strictly and preserves last-good files.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            names = ('models.json', 'offerings.json', 'latest_prices.json',
                     'price_history.csv', 'price_history.json', 'changes.json', 'status.json')
            for name in names:
                (root / name).write_bytes((ROOT / 'data' / name).read_bytes())
            with patch('providers.expanded.fetch_text', return_value=json.dumps(vercel_catalog)):
                self.assertEqual(run(root, ['vercel'], strict=True), 0)
            last_good = {name: (root / name).read_bytes() for name in ('offerings.json', 'latest_prices.json', 'price_history.csv')}
            incomplete = copy.deepcopy(vercel_catalog)
            incomplete['data'] = [row for row in incomplete['data'] if row['id'] != 'moonshotai/kimi-k3']
            with patch('providers.expanded.fetch_text', return_value=json.dumps(incomplete)):
                self.assertEqual(run(root, ['vercel'], strict=True), 1)
            for name, raw in last_good.items():
                self.assertEqual((root / name).read_bytes(), raw)
            state = next(p for p in json.loads((root / 'status.json').read_text())['providers'] if p['id'] == 'vercel')
            self.assertEqual(state['state'], 'error')


if __name__ == '__main__':
    unittest.main()
