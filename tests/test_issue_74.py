"""Regression tests for the December 4 official pricing document changes."""
import hashlib
import json
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from providers.coverage_expansion import PUBLIC_SOURCES
from providers.coverage_quotes import UPSTAGE_COMPATIBILITY, UPSTAGE_VERSION_HISTORY, reviewed_quotes
from providers.expanded import INVENTORY_PROVIDERS
from providers.policy import POLICIES
from providers.reviewed_inventory import reviewed_quotes as expanded_quotes
from scripts.catalog_inventory import normalize_inventory
from scripts.normalize import catalog
from test_coverage_expansion import payload


FIXTURES = Path(__file__).parent / 'fixtures'
CURRENT = FIXTURES / 'issue-74'


class CollectionIssue74Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.aliases = catalog()

    def test_public_excerpts_match_manifest(self):
        for name, capture in json.loads((CURRENT / 'manifest.json').read_text()).items():
            excerpt = (CURRENT / name).read_bytes()
            with self.subTest(name=name):
                self.assertEqual(len(excerpt), capture['excerpt_bytes'])
                self.assertEqual(hashlib.sha256(excerpt).hexdigest(), capture['excerpt_sha256'])

    def test_minimax_legacy_panel_preserves_tiered_quotes_and_native_evidence(self):
        source = INVENTORY_PROVIDERS['minimax']
        earlier = json.loads((FIXTURES / 'provider-comparisons/minimax-tabs.json').read_text())
        expected = expanded_quotes('minimax', earlier, self.aliases, source.SOURCE)
        body = (CURRENT / 'minimax-llm.md').read_text()
        # A table after the accordion keeps the same native identity when the nested rows are read.
        video = '\n## Video\n\n| Model | Price |\n| --- | --- |\n| Example Video | $1 per second |\n'
        with patch('providers.expanded.fetch_text', return_value=body + video):
            current = source.collect(self.aliases)
        self.assertIsNone(current.parse_error)
        self.assertEqual(current.records, expected)
        self.assertEqual(json.loads(current.source_payload)['documents'][0]['body'], body + video)

        native, _ = normalize_inventory('minimax', current.source_payload, current.source_kind)
        legacy = [row for row in native['records'] if 'Legacy Models' in row['scope']['headings']]
        self.assertEqual(len(legacy), 4)
        self.assertCountEqual([row['scope']['headings'][-1] for row in legacy],
                              ['Standard', 'Standard', 'Priority\\*', 'Priority\\*'])
        self.assertTrue(all(row['rates'] and not row['comparison_eligible'] for row in legacy))
        self.assertTrue(any('MiniMax-M4' in row['label'] for row in native['records']))
        video_row, = [row for row in native['records'] if row['label'] == 'Example Video']
        self.assertEqual(video_row['scope']['table'], 1)

        for change, broken in (
            ('tab nesting', body.replace('> > [tab] Priority', '> [tab] Priority')),
            ('accordion name', body.replace('Legacy Models', 'Unreviewed Models')),
            ('prompt bands', body.replace('512k', '256k')),
            ('discount', body.replace('\\$0.30', '\\$0.20')),
            ('duplicate accordion', body + '\n' + body[body.index('> [accordion]'):]),
        ):
            candidate = {'documents': [{'source_url': source.SOURCE, 'body': broken}]}
            with self.subTest(change=change), self.assertRaises(ValueError):
                expanded_quotes('minimax', candidate, self.aliases, source.SOURCE)

    def test_upstage_keeps_exact_dated_snapshots_after_mini_alias_redirect(self):
        source = PUBLIC_SOURCES['upstage']
        earlier = payload('upstage')
        with patch.dict(POLICIES, {'upstage': {}}):
            expected = reviewed_quotes('upstage', earlier, self.aliases)
            responses = {doc['source_url']: doc['body'] for doc in earlier['documents']}
            responses.update({
                source.documents[2]: (FIXTURES / 'issue-59/upstage-pro.md').read_text(),
                source.documents[3]: (CURRENT / 'upstage-mini.md').read_text(),
                UPSTAGE_COMPATIBILITY: (CURRENT / 'upstage-chat.md').read_text(),
                UPSTAGE_VERSION_HISTORY: (FIXTURES / 'issues-69-70/upstage-history.md').read_text(),
            })
            with patch('providers.coverage_expansion.fetch_text', side_effect=responses.__getitem__), \
                    patch('providers.coverage_expansion.datetime') as clock:
                clock.now.return_value = datetime(2026, 12, 4)
                current = source.collect(self.aliases)
                clock.now.return_value = datetime(2026, 12, 30)
                sunset = source.collect(self.aliases)
            self.assertIsNone(current.parse_error)
            self.assertCountEqual(current.records, expected)
            self.assertTrue(all(row['pricing_scope_unverified'] for row in current.records))
            self.assertEqual(set(current.source_urls), set(responses))
            self.assertIn('announced sunset', sunset.parse_error)
            self.assertEqual(sunset.records, [])

            native, _ = normalize_inventory('upstage', current.source_payload, current.source_kind)
            self.assertTrue(all(row['scope']['source_url'] != UPSTAGE_VERSION_HISTORY for row in native['records']))
            capture = json.loads(current.source_payload)
            history = capture.pop('version_history')
            with self.assertRaisesRegex(ValueError, 'official version history witness'):
                reviewed_quotes('upstage', capture, self.aliases)
            capture['version_history'] = history
            model = next(doc for doc in capture['documents'] if doc['source_url'] == source.documents[3])
            model['body'] = model['body'].replace('### solar-mini-4-260922', '### solar-mini-4-5-261203')
            with self.assertRaisesRegex(ValueError, 'version/alias binding changed'):
                reviewed_quotes('upstage', capture, self.aliases)


if __name__ == '__main__':
    unittest.main()
