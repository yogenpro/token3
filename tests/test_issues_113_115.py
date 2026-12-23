"""Regression tests for December 23 Perplexity collection failure (issues #113-#115)."""
import copy
import hashlib
import json
import unittest
from pathlib import Path

from providers.coverage_quotes import AGENT_MODELS, reviewed_quotes
from scripts.catalog_inventory import normalize_inventory
from scripts.normalize import catalog
from test_coverage_expansion import payload as baseline_payload

FIXTURES = Path(__file__).parent / 'fixtures'
CAPTURES = FIXTURES / 'issues-113-115'


class PerplexityIssues113Through115Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.aliases = catalog()
        cls.live_body = (CAPTURES / 'perplexity-agent.md').read_text()

    def live_payload(self, body=None):
        data = baseline_payload('perplexity')
        for doc in data['documents']:
            if doc['source_url'] == AGENT_MODELS:
                doc['body'] = self.live_body if body is None else body
        return data

    def test_public_capture_provenance(self):
        manifest = json.loads((CAPTURES / 'manifest.json').read_text())
        for filename, info in manifest['sources'].items():
            raw = (CAPTURES / filename).read_bytes()
            with self.subTest(filename=filename):
                self.assertEqual(len(raw), info['excerpt_bytes'])
                self.assertEqual(hashlib.sha256(raw).hexdigest(), info['excerpt_sha256'])
                self.assertLess(len(raw), 64 * 1024)
                self.assertRegex(info['parent_sha256'], r'^[a-f0-9]{64}$')
                self.assertGreaterEqual(info['parent_bytes'], info['excerpt_bytes'])
        self.assertIn('## Reasoning effort', self.live_body)
        self.assertIn('| `perplexity/deepseek-v4-pro-0813` | All seven values |', self.live_body)

    def test_perplexity_reasoning_effort_table_preserves_all_five_reviewed_quotes_and_native_evidence(self):
        expected = reviewed_quotes('perplexity', baseline_payload('perplexity'), self.aliases)
        actual = reviewed_quotes('perplexity', self.live_payload(), self.aliases)
        self.assertEqual(len(actual), 5)
        self.assertEqual(actual, expected)
        self.assertEqual(
            {r['provider_model_id'] for r in actual},
            {
                'perplexity/glm-5.3',
                'perplexity/glm-5.3-flash',
                'perplexity/deepseek-v4-pro-0813',
                'perplexity/kimi-k3',
                'perplexity/sonar',
            },
        )
        native, _ = normalize_inventory('perplexity', json.dumps(self.live_payload()), 'documentation')
        self.assertTrue(native['records'])
        self.assertTrue(all(r['comparison_eligible'] is False for r in native['records']))
        self.assertTrue(any('perplexity/hydra-1-flash' in str(r) for r in native['records']))
        self.assertTrue(any('Values that return HTTP 400' in str(r) for r in native['records']))

    def test_perplexity_available_models_scope_still_fails_closed(self):
        cases = [
            ('missing Available Models heading', self.live_body.replace('## Available Models', '## Models')),
            ('repeated Available Models heading', self.live_body + '\n## Available Models\n'),
            ('missing USD currency witness', self.live_body.replace('"currency": "USD"', '"currency": "EUR"')),
            ('changed input denominator in Available Models',
             self.live_body.replace('> | Model | Input (\\$/1M) | Output (\\$/1M) | Cache read (\\$/1M) | Service tiers | Docs |\n> | - | - | - | - | - | - |\n> | `perplexity/deepseek-v4-pro-0813`',
                                    '> | Model | Input (\\$/1K) | Output (\\$/1M) | Cache read (\\$/1M) | Service tiers | Docs |\n> | - | - | - | - | - | - |\n> | `perplexity/deepseek-v4-pro-0813`')),
            ('added non-default service tier',
             self.live_body.replace('| `perplexity/deepseek-v4-pro-0813` | 1.32 | 3.96 | 0.044 | — | — |',
                                    '| `perplexity/deepseek-v4-pro-0813` | 1.32 | 3.96 | 0.044 | `priority` | — |')),
            ('conditional rate on tracked model',
             self.live_body.replace('| `perplexity/deepseek-v4-pro-0813` | 1.32 | 3.96 | 0.044 | — | — |',
                                    '| `perplexity/deepseek-v4-pro-0813` | 1.32 (≤200k) | 3.96 | 0.044 | — | — |')),
            ('duplicate tracked row inside Available Models',
             self.live_body.replace('> | `perplexity/deepseek-v4-pro-0813` | 1.32 | 3.96 | 0.044 | — | — |',
                                    '> | `perplexity/deepseek-v4-pro-0813` | 1.32 | 3.96 | 0.044 | — | — |\n> | `perplexity/deepseek-v4-pro-0813` | 1.32 | 3.96 | 0.044 | — | — |')),
            ('unexpected non-pricing table inside Available Models',
             self.live_body.replace('## Service tiers',
                                    '| Model | Values that return HTTP 400 |\n| - | - |\n| `perplexity/deepseek-v4-pro-0813` | All seven values |\n\n## Service tiers')),
            ('missing tracked model',
             self.live_body.replace('| `perplexity/sonar` | 0.25 | 2.50 | 0.0625 | — | — |', '')),
        ]
        for label, broken in cases:
            self.assertNotEqual(broken, self.live_body, f'Mutation was a no-op: {label}')
            with self.subTest(change=label), self.assertRaises(ValueError):
                reviewed_quotes('perplexity', self.live_payload(copy.copy(broken)), self.aliases)


if __name__ == '__main__':
    unittest.main()
