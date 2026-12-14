"""Regression coverage for DeepSeek Flash served-version review (#94)."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from providers.deepseek_pricing import parse_models
from providers.expanded import INVENTORY_PROVIDERS
from providers.reviewed_inventory import reviewed_quotes
from scripts.collect import read_history, run
from scripts.normalize import catalog

FIXTURES = Path(__file__).parent / "fixtures"
CURRENT = FIXTURES / "issue-94"
ECONOMIC_FIELDS = (
    "provider", "provider_model_id", "service_tier", "region", "variant",
    "min_input_tokens", "max_input_tokens", "currency",
    "input_per_million", "output_per_million", "cache_read_per_million", "cache_write_per_million",
)


class DeepSeekIssue94Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.aliases = catalog()
        cls.collector = INVENTORY_PROVIDERS["deepseek"]
        cls.excerpt = (CURRENT / "deepseek.html").read_bytes()
        cls.body = cls.excerpt.decode("utf-8")

    def quotes(self, body):
        payload = {"documents": [{"body": body, "source_url": self.collector.SOURCE}]}
        return reviewed_quotes("deepseek", payload, self.aliases, self.collector.fetch_source)

    def test_public_excerpt_matches_manifest(self):
        manifest = json.loads((CURRENT / "manifest.json").read_text())
        self.assertEqual(manifest["official_source"], self.collector.fetch_source)
        self.assertEqual(len(self.excerpt), manifest["excerpt_bytes"])
        self.assertEqual(hashlib.sha256(self.excerpt).hexdigest(), manifest["excerpt_sha256"])

    def test_reviewed_flash_1214_version_preserves_all_four_quotes_and_identities(self):
        models = parse_models(self.body)
        self.assertEqual({m["native_id"]: m["version"] for m in models}, {
            "deepseek-flash": "DeepSeek-V4.1-Flash-1214",
            "deepseek-v4-pro": "DeepSeek-V4-Pro-0813",
        })

        records = self.quotes(self.body)
        self.assertEqual(len(records), 4)
        by_key = {(r["provider_model_id"], r["variant"]): r for r in records}
        self.assertEqual(set(by_key), {
            ("deepseek-flash", "peak"), ("deepseek-flash", "off-peak"),
            ("deepseek-v4-pro", "peak"), ("deepseek-v4-pro", "off-peak"),
        })
        self.assertEqual((by_key[("deepseek-flash", "peak")]["input_per_million"],
                          by_key[("deepseek-flash", "peak")]["output_per_million"],
                          by_key[("deepseek-flash", "peak")]["cache_read_per_million"]), (0.3, 1.2, 0.006))
        self.assertEqual((by_key[("deepseek-flash", "off-peak")]["input_per_million"],
                          by_key[("deepseek-flash", "off-peak")]["output_per_million"],
                          by_key[("deepseek-flash", "off-peak")]["cache_read_per_million"]), (0.15, 0.6, 0.003))
        self.assertIn("Served version DeepSeek-V4.1-Flash-1214.", by_key[("deepseek-flash", "peak")]["pricing_notes"])
        self.assertIn("Served version DeepSeek-V4-Pro-0813.", by_key[("deepseek-v4-pro", "peak")]["pricing_notes"])

        # Applying the reviewed update preserves offering IDs and creates zero fabricated price changes.
        source_data = FIXTURES.parent.parent / "data"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("offerings.json", "latest_prices.json", "price_history.csv", "changes.json"):
                (root / name).write_bytes((source_data / name).read_bytes())
            before_offers = [o for o in json.loads((root / "offerings.json").read_text()) if o["provider"] == "deepseek"]
            before_ids = {o["id"] for o in before_offers}
            before_history = read_history(root / "price_history.csv")
            with patch("providers.expanded.fetch_text", return_value=self.body):
                self.assertEqual(run(root, ["deepseek"], strict=True), 0)
            after_offers = [o for o in json.loads((root / "offerings.json").read_text()) if o["provider"] == "deepseek"]
            self.assertEqual({o["id"] for o in after_offers}, before_ids)
            self.assertEqual(read_history(root / "price_history.csv"), before_history)
            flash_offers = [o for o in after_offers if o["provider_model_id"] == "deepseek-flash"]
            self.assertEqual(len(flash_offers), 2)
            self.assertTrue(all("Served version DeepSeek-V4.1-Flash-1214." in o["pricing_notes"] for o in flash_offers))

    def test_superseded_and_unreviewed_versions_or_schedules_still_fail_closed(self):
        for original, replacement in (
            ("DeepSeek-V4.1-Flash-1214", "DeepSeek-V4.1-Flash-1017"),
            ("DeepSeek-V4.1-Flash-1214", "DeepSeek-V4.1-Flash-1220"),
            ("DeepSeek-V4-Pro-0813", "DeepSeek-V4-Pro-1214"),
            ("Peak hours are 01:00", "Peak hours are 02:00"),
        ):
            self.assertIn(original, self.body)
            with self.subTest(replacement=replacement), self.assertRaisesRegex(ValueError, "requires new review"):
                self.quotes(self.body.replace(original, replacement))


if __name__ == "__main__":
    unittest.main()
