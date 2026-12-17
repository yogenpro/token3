"""Regression for failed daily collection run 50059418424 (openai).

The public pricing document reworded its Short/Long band statement, so the
curated parser could not verify the 272,000-token boundary and refused the whole
snapshot. The parser must accept the recorded wording while still requiring an
explicit 272,000-token boundary, and must reproduce the last-good reviewed
rates, bands, capacities and retention scope exactly. Excerpts and mutations
here are test-only inputs, never observations or historical evidence.
"""
import unittest
from pathlib import Path

from providers import openai

FIXTURES = Path(__file__).parent / 'fixtures'
EXCERPT = FIXTURES / 'recovery-50059418424-standard-boundary.md'
SENTENCE = ("For models and service tiers with **Long** rates, use **Short** for requests with up to "
            "272,000 input tokens, including cached input. Above 272,000 input tokens, Long rates "
            "apply to all input and output tokens in that request.")
LEGACY = "Short context: \u2264272K input tokens. Long context: >272K input tokens."
PREVIOUS = "Use **Short** for up to 272,000 input tokens. Above that, use **Long** where available."
ALIASES = {
    'gpt-6-luna': 'gpt-6-luna',
    'gpt-6.1-terra': 'gpt-6.1-terra',
    'gpt-6-astra': 'gpt-6-astra',
    'gpt-5.5': 'gpt-5.5',
    'gpt-5.4-2026-03-05': 'gpt-5.4-2026-03-05',
    'gpt-5.4-mini-2026-03-17': 'gpt-5.4-mini-2026-03-17',
    'gpt-4o-mini': 'gpt-4o-mini',
}
REVIEWED = {
    ('gpt-6-luna', 0, 272000): (0.1, 0.5, 0.01, 0.125, 'short prompt'),
    ('gpt-6-luna', 272001, None): (0.2, 0.75, 0.02, 0.25, 'long prompt'),
    ('gpt-6.1-terra', 0, 272000): (1.0, 5.0, 0.05, 1.25, 'short prompt'),
    ('gpt-6.1-terra', 272001, None): (2.0, 7.5, 0.1, 2.5, 'long prompt'),
    ('gpt-6-astra', 0, 272000): (10.0, 50.0, 1.0, 12.5, 'short prompt'),
    ('gpt-6-astra', 272001, None): (20.0, 75.0, 2.0, 25.0, 'long prompt'),
    ('gpt-5.5', 0, 272000): (5.0, 30.0, 0.5, None, 'short prompt'),
    ('gpt-5.5', 272001, None): (10.0, 45.0, 1.0, None, 'long prompt'),
    ('gpt-5.4-2026-03-05', 0, 272000): (2.5, 15.0, 0.25, None, 'short prompt'),
    ('gpt-5.4-2026-03-05', 272001, None): (5.0, 22.5, 0.5, None, 'long prompt'),
    ('gpt-5.4-mini-2026-03-17', 0, None): (0.75, 4.5, 0.075, None, 'standard'),
    ('gpt-4o-mini', 0, None): (0.15, 0.6, 0.075, None, 'standard'),
}


class OpenAIRecoveryBoundaryTests(unittest.TestCase):
    def records(self, body):
        return openai.parse(body, ALIASES).records

    def test_recorded_short_context_boundary_wording_reproduces_reviewed_quotes(self):
        body = EXCERPT.read_text(encoding='utf-8')
        self.assertIn(SENTENCE, body)
        records = self.records(body)
        actual = {}
        for record in records:
            key = (record['provider_model_id'], record['min_input_tokens'], record['max_input_tokens'])
            actual[key] = (record['input_per_million'], record['output_per_million'],
                           record['cache_read_per_million'], record['cache_write_per_million'],
                           record['variant'])
        self.assertEqual(actual, REVIEWED)
        for record in records:
            self.assertEqual(record['currency'], 'USD')
            self.assertEqual(record['region'], 'global')
            self.assertEqual(record['service_tier'], 'standard')
            self.assertEqual(record['source_url'], openai.SOURCE)
            self.assertIsNone(record['quantization'])

    def test_reviewed_band_limits_capacities_and_thirty_minute_write_scope(self):
        records = self.records(EXCERPT.read_text(encoding='utf-8'))
        self.assertEqual(len(records), 12)
        by_key = {}
        for record in records:
            by_key[(record['provider_model_id'], record['min_input_tokens'])] = record
        short = by_key[('gpt-6-astra', 0)]
        self.assertEqual((short['max_input_tokens'], short['variant']), (272000, 'short prompt'))
        long_band = by_key[('gpt-6-astra', 272001)]
        self.assertEqual((long_band['max_input_tokens'], long_band['variant']), (None, 'long prompt'))
        # Reviewed 30-minute writes only; the 12-hour column is a separate scope.
        luna = by_key[('gpt-6-luna', 0)]
        self.assertEqual((luna['cache_write_per_million'], luna['cache_read_per_million']), (0.125, 0.01))
        for record in records:
            if record['cache_write_per_million'] is not None:
                self.assertIn('30-minute retention only', record['pricing_notes'])
                self.assertIn('12-hour writes remain native-only', record['pricing_notes'])
            else:
                self.assertNotIn('30-minute retention only', record['pricing_notes'])
        mini = by_key[('gpt-5.4-mini-2026-03-17', 0)]
        self.assertEqual((mini['context_window'], mini['max_output_tokens'], mini['max_input_tokens']),
                         (400000, 128000, None))
        self.assertIsNone(mini['cache_write_per_million'])
        gpt54 = by_key[('gpt-5.4-2026-03-05', 0)]
        self.assertEqual((gpt54['context_window'], gpt54['max_output_tokens']), (1050000, 128000))

    def test_reviewed_legacy_and_previous_boundary_wording_still_parse_identically(self):
        body = EXCERPT.read_text(encoding='utf-8')
        expected = self.records(body)
        for index, statement in enumerate((LEGACY, PREVIOUS)):
            with self.subTest(statement=index):
                mutated = body.replace(SENTENCE, statement)
                self.assertNotEqual(mutated, body)
                self.assertEqual(self.records(mutated), expected)

    def test_absent_or_differently_bounded_statement_still_fails_closed(self):
        body = EXCERPT.read_text(encoding='utf-8')
        mutated_bodies = (
            body.replace(SENTENCE, 'Speed'),
            body.replace('up to 272,000 input tokens, including', 'up to 200,000 input tokens, including'),
            body.replace('Above 272,000 input tokens', 'Above 200,000 input tokens'),
            body.replace('use **Short** for requests with up to', 'use **Short** for requests below'),
            body.replace('Long rates apply to all input and output tokens', 'Long rates apply to some tokens'),
        )
        for index, mutated in enumerate(mutated_bodies):
            with self.subTest(mutation=index):
                self.assertNotEqual(mutated, body)
                with self.assertRaises(ValueError):
                    self.records(mutated)

    def test_batch_scope_rates_and_boundary_are_not_standard_evidence(self):
        body = EXCERPT.read_text(encoding='utf-8')
        terra = next(r for r in self.records(body)
                     if r['provider_model_id'] == 'gpt-6.1-terra' and r['min_input_tokens'] == 0)
        self.assertEqual((terra['input_per_million'], terra['output_per_million']), (1.0, 5.0))
        moved = body.replace(SENTENCE, '')
        moved = moved.replace('### Batch pricing data', '### Batch pricing data\n\n' + SENTENCE)
        self.assertNotEqual(moved, body)
        with self.assertRaises(ValueError):
            self.records(moved)

    def test_missing_long_context_rate_for_tracked_model_still_fails_closed(self):
        body = EXCERPT.read_text(encoding='utf-8')
        row = '| gpt-6-astra | $10.00 | $50.00 | $1.00 | $12.50 | $25.00 | $20.00 | $75.00 | $2.00 | $25.00 | $50.00 |'
        self.assertIn(row, body)
        broken = body.replace(row, '| gpt-6-astra | $10.00 | $50.00 | $1.00 | $12.50 | $25.00 | - | - | - | - | - |')
        with self.assertRaises(ValueError):
            self.records(broken)

    def test_missing_or_changed_token_denominator_still_fails_closed(self):
        body = EXCERPT.read_text(encoding='utf-8')
        for index, mutated in enumerate((body.replace('Prices per 1M tokens.', 'Prices per 1K tokens.'),
                                        body.replace('Prices per 1M tokens.', ''))):
            with self.subTest(mutation=index):
                with self.assertRaises(ValueError):
                    self.records(mutated)


if __name__ == '__main__':
    unittest.main()
