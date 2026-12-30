"""Regression tests for December 20-22 collection failures (issues #106-#111)."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from providers import moonshot
from providers.expanded import INVENTORY_PROVIDERS
from providers.policy import POLICIES, excluded_model_ids
from providers.reviewed_inventory import vercel_quotes
from scripts.catalog_inventory import normalize_inventory
from scripts.collect import read_history, run
from scripts.normalize import ROOT, catalog

FIXTURES = Path(__file__).parent / 'fixtures'
CAPTURES = FIXTURES / 'issues-106-111'
PRIOR_VERCEL_EXCLUSIONS = [
    'nvidia/nemotron-3-nano-30b-a3b',
    'inception/mercury-2',
    'inception/mercury-2.5',
    'minimax/minimax-m2',
]
NEW_EXCLUDED = 'minimax/minimax-m2.7'
VERCEL_EXCLUSIONS = set(PRIOR_VERCEL_EXCLUSIONS) | {NEW_EXCLUDED}
VERCEL_SOURCE = INVENTORY_PROVIDERS['vercel'].SOURCE


class CollectionIssues106Through111Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.aliases = catalog()
        cls.vercel_bindings = cls.aliases.for_provider('vercel')

    def test_public_capture_provenance_and_conflicting_vercel_page(self):
        manifest = json.loads((CAPTURES / 'manifest.json').read_text())
        for filename, info in manifest['sources'].items():
            raw = (CAPTURES / filename).read_bytes()
            with self.subTest(filename=filename):
                self.assertEqual(len(raw), info['excerpt_bytes'])
                self.assertEqual(hashlib.sha256(raw).hexdigest(), info['excerpt_sha256'])
                self.assertLess(len(raw), 128 * 1024)
                self.assertRegex(info['parent_sha256'], r'^[a-f0-9]{64}$')
                self.assertGreaterEqual(info['parent_bytes'], info['excerpt_bytes'])
        model_page = (CAPTURES / 'vercel-model.md').read_text()
        self.assertIn(NEW_EXCLUDED, model_page)
        payload = json.loads((CAPTURES / 'vercel-reviewed.json').read_text())
        present = {row['id'] for row in payload['catalog']['data']}
        self.assertEqual(set(self.vercel_bindings) - present, VERCEL_EXCLUSIONS)

    def test_kimi_four_row_k3_table_preserves_reviewed_quotes_and_captures_native_model(self):
        before = (FIXTURES / 'issue-35/moonshot.html.txt').read_text()
        after = (CAPTURES / 'moonshot.html.txt').read_text()
        self.assertEqual(moonshot.parse(after, self.aliases).records,
                         moonshot.parse(before, self.aliases).records)
        parsed = moonshot.parse(after, self.aliases)
        self.assertEqual([r['provider_model_id'] for r in parsed.records],
                         ['kimi-k3', 'kimi-k2.7-code', 'kimi-k2.6'])

        native, _ = normalize_inventory('moonshot', after, 'documentation')
        old_native, _ = normalize_inventory('moonshot', before, 'documentation')
        self.assertEqual(len(native['records']), 7)
        self.assertTrue(all(r['comparison_eligible'] is False for r in native['records']))
        old_by_id = {r['native_id']: r for r in old_native['records']}
        new_by_id = {r['native_id']: r for r in native['records']}
        for native_id, old_record in old_by_id.items():
            self.assertEqual(new_by_id[native_id], old_record)
        flash = new_by_id['kimi-k3.2-flash']
        self.assertEqual(flash['billing']['cells'],
                         ['kimi-k3.2-flash', '$0.30 / MTok', '$1.20 / MTok',
                          '$0.006 / MTok', '$0.30 / MTok', '$0.60 / MTok'])

    def test_kimi_multi_row_tables_still_fail_closed(self):
        body = (CAPTURES / 'moonshot.html.txt').read_text()
        k3_flash_row = '[_jsx(_components.a,{href:`/guide/kimi-k3-2-flash-quickstart`,children:`kimi-k3.2-flash`}),`$0.30 / MTok`,`$1.20 / MTok`,`$0.006 / MTok`,`$0.30 / MTok`,`$0.60 / MTok`],'
        k3_pro_row = '[_jsx(_components.a,{href:`/guide/kimi-k3-1-pro-quickstart`,children:`kimi-k3.1-pro`}),`$2.00 / MTok`,`$10.00 / MTok`,`$0.20 / MTok`,`$2.00 / MTok`,`$4.00 / MTok`],'
        for label, broken in [
            ('truncated K3 table (<3 rows)', body.replace(k3_flash_row + k3_pro_row, '')),
            ('truncated K2 table (<3 rows)', body.replace('[`kimi-k2.7-code-highspeed`,`$1.90 / MTok`,`$8.00 / MTok`,`$0.38 / MTok`],', '')),
            ('duplicate in K3 table', body.replace('children:`kimi-k3.2-flash`', 'children:`kimi-k3`')),
            ('duplicate across K3 and K2 tables', body.replace('[`kimi-k2.7-code-highspeed`,', '[`kimi-k3.2-flash`,')),
            ('missing tracked K3 model', body.replace('children:`kimi-k3`', 'children:`kimi-k3-other`')),
            ('missing tracked K2 model', body.replace('[`kimi-k2.6`,', '[`kimi-k2-other`,')),
            ('reviewed model moved between series tables',
             body.replace('children:`kimi-k3`', 'children:`kimi-k2.6`').replace('[`kimi-k2.6`,', '[`kimi-k3`,')),
            ('JS expression row', body.replace('[_jsx(_components.a,{href:`/guide/kimi-k3-2-flash-quickstart`,children:`kimi-k3.2-flash`})', '[getModel()')),
            ('changed unit', body.replace('`$0.30 / MTok`', '`$0.30 / hour`', 1)),
            ('changed column header', body.replace('title:`Input`', 'title:`Prompt`', 1)),
            ('changed K2 retirement notice', body.replace('December 2026', 'January 2027')),
        ]:
            self.assertNotEqual(broken, body, f'Test mutation was a no-op: {label}')
            with self.subTest(change=label), self.assertRaises(ValueError):
                moonshot.parse(broken, self.aliases)

    def test_vercel_minimax_m2_7_exclusion_is_exact_and_preserves_remaining_bindings(self):
        self.assertTrue(VERCEL_EXCLUSIONS <= excluded_model_ids('vercel'))
        payload = json.loads((CAPTURES / 'vercel-reviewed.json').read_text())

        # Without the December 22 exclusion, the live API listing fails closed on minimax/minimax-m2.7.
        with patch.dict(POLICIES, {'vercel': dict(POLICIES['vercel'], excluded_model_ids=PRIOR_VERCEL_EXCLUSIONS)}):
            with self.assertRaisesRegex(ValueError, 'Tracked model.*missing.*minimax/minimax-m2\\.7'):
                vercel_quotes(payload, self.vercel_bindings, VERCEL_SOURCE)

        remaining = {k: v for k, v in self.vercel_bindings.items() if k not in VERCEL_EXCLUSIONS}
        with patch.dict('providers.policy.POLICIES', {}, clear=True):
            expected = vercel_quotes(payload, remaining, VERCEL_SOURCE)
        with patch.dict(POLICIES, {'vercel': dict(POLICIES['vercel'], excluded_model_ids=sorted(VERCEL_EXCLUSIONS))}):
            actual = vercel_quotes(payload, self.vercel_bindings, VERCEL_SOURCE)
            self.assertEqual(actual, expected)
            self.assertEqual({r['provider_model_id'] for r in actual}, set(remaining))
            self.assertNotIn(NEW_EXCLUDED, {r['provider_model_id'] for r in actual})

            # Reappearance in the API does not resume excluded quotes, while native evidence survives.
            legacy = json.loads((FIXTURES / 'issue-38/vercel-reviewed.json').read_text())['catalog']['data']
            restored = next(row for row in legacy if row['id'] == NEW_EXCLUDED)
            with_restored = {'data': payload['catalog']['data'] + [restored]}
            with patch('providers.expanded.fetch_text', return_value=json.dumps(with_restored)):
                result = INVENTORY_PROVIDERS['vercel'].collect(self.aliases)
            self.assertIsNone(result.parse_error)
            self.assertFalse(result.authoritative_catalog)
            self.assertEqual(result.records, actual)
            native, _ = normalize_inventory('vercel', result.source_payload, result.source_kind)
            self.assertIn(NEW_EXCLUDED, {row['native_id'] for row in native['records']})
            self.assertTrue(all(row['comparison_eligible'] is False for row in native['records']))

            # Other MiniMax/Vercel bindings remain mandatory under the December 22 policy.
            for mid in ('minimax/minimax-m2.1', 'minimax/minimax-m2.5', 'minimax/minimax-m3', 'inception/mercury-3'):
                without = {'catalog': {'data': [row for row in payload['catalog']['data'] if row['id'] != mid]}}
                with self.subTest(mid=mid), self.assertRaisesRegex(ValueError, 'Tracked model.*missing.*' + mid):
                    vercel_quotes(without, self.vercel_bindings, VERCEL_SOURCE)

    def test_collection_retains_excluded_vercel_m2_7_prices_history_and_availability(self):
        payload = json.loads((CAPTURES / 'vercel-reviewed.json').read_text())['catalog']
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            names = ('models.json', 'offerings.json', 'latest_prices.json',
                     'price_history.csv', 'price_history.json', 'changes.json', 'status.json')
            for name in names:
                (root / name).write_bytes((ROOT / 'data' / name).read_bytes())
            before = {name: json.loads((root / name).read_text()) for name in names if name.endswith('.json')}
            retained = [row for row in before['offerings.json']
                        if row['provider'] == 'vercel' and row['provider_model_id'] == NEW_EXCLUDED]
            self.assertEqual(len(retained), 1)
            ids = {row['id'] for row in retained}
            old_history = read_history(root / 'price_history.csv')
            with patch.dict(POLICIES, {'vercel': dict(POLICIES['vercel'], excluded_model_ids=sorted(VERCEL_EXCLUSIONS))}):
                with patch('providers.expanded.fetch_text', return_value=json.dumps(payload)):
                    self.assertEqual(run(root, ['vercel'], strict=True), 0)
                after_offerings = json.loads((root / 'offerings.json').read_text())
                self.assertEqual([row for row in after_offerings if row['id'] in ids], retained)
                after_prices = json.loads((root / 'latest_prices.json').read_text())
                self.assertEqual([row for row in after_prices if row['offering_id'] in ids],
                                 [row for row in before['latest_prices.json'] if row['offering_id'] in ids])
                self.assertEqual(read_history(root / 'price_history.csv')[:len(old_history)], old_history)
                after_changes = json.loads((root / 'changes.json').read_text())
                self.assertEqual([row for row in after_changes if row['offering_id'] in ids],
                                 [row for row in before['changes.json'] if row['offering_id'] in ids])

                # An unrelated missing binding still fails strictly and preserves last-good files.
                last_good = {name: (root / name).read_bytes() for name in ('offerings.json', 'latest_prices.json', 'price_history.csv')}
                incomplete = copy.deepcopy(payload)
                incomplete['data'].pop(0)
                with patch('providers.expanded.fetch_text', return_value=json.dumps(incomplete)):
                    self.assertEqual(run(root, ['vercel'], strict=True), 1)
                for name, raw in last_good.items():
                    self.assertEqual((root / name).read_bytes(), raw)
                state = next(p for p in json.loads((root / 'status.json').read_text())['providers'] if p['id'] == 'vercel')
                self.assertEqual(state['state'], 'error')


if __name__ == '__main__':
    unittest.main()
