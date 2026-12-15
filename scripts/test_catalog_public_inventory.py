import json
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path

from check_public_inventory import SOURCES, capture, review
from compare_catalog import CatalogError


class PublicInventoryTest(unittest.TestCase):
    def test_duplicate_ids_do_not_hide_a_different_record(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / sha256(SOURCES["evren"][0].encode()).hexdigest()
            path.write_text(json.dumps({"models": [{"api_name": "a"}, {"api_name": "a"}]}))
            with self.assertRaises(CatalogError):
                capture(root, "evren")

    def test_deepinfra_context_and_base_token_rates_are_exact(self):
        row = {"capabilities": {"tools": True}, "limits": {"context_tokens": 4096},
               "price_observations": [{"rates": [{"meter": side + "_tokens", "amount": "1.23", "per": 1000000}
                                                 for side in ("input", "output")]}]}
        remote = {"tags": ["tools"], "max_tokens": 4096,
                  "pricing": {"cents_per_input_token": "0.000123", "cents_per_output_token": "0.000123"}}
        self.assertEqual(review("deepinfra", row, remote)[1], [])
        remote["pricing"]["cents_per_output_token"] = "0.00012300000000001"
        remote["tags"] = []
        self.assertEqual(review("deepinfra", row, remote)[1], ["tools", "output"])

    def test_openrouter_prices_change_after_the_published_cutoff(self):
        row = {"capabilities": {}, "limits": {"context_tokens": 1000000, "max_output_tokens": 4096},
               "price_observations": [{"max_input_tokens": 272000, "rates": []},
                                      {"min_input_tokens": 272001, "rates": []}]}
        live = {"supported_parameters": [], "architecture": {"input_modalities": ["text"]},
                "context_length": 1000000, "top_provider": {"max_completion_tokens": 4096},
                "pricing": {"overrides": [{"min_prompt_tokens": 272000}]}}
        self.assertEqual(review("openrouter", row, live)[1], [])
        live["pricing"]["overrides"][0]["min_prompt_tokens"] -= 1
        self.assertEqual(review("openrouter", row, live)[1], ["cutoff", "start"])

    def test_public_false_and_unreported_media_are_distinct(self):
        row = {"capabilities": {"tools": True, "vision": True, "video_input": False,
                                "structured_output": True, "reasoning": True},
               "limits": {"context_tokens": 4096, "max_output_tokens": 1024},
               "reasoning": {"effortForwarded": True}, "price_observations": []}
        live = {"task": "chat", "capabilities": {"tools": True, "image_input": True, "thinking": True,
                                                 "reasoning_effort": False, "response_format": True},
                "context_length": 4096, "max_output_tokens": 1024, "pricing": {}}
        checks, errors = review("evren", row, live)
        self.assertEqual(errors, ["effort", "tiers"])
        self.assertNotIn("video_input", checks)
        live["capabilities"]["video_input"] = True
        self.assertIn("video_input", review("evren", row, live)[1])
