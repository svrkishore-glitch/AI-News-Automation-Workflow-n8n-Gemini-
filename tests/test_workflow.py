"""Validation tests for the sanitized n8n workflow export."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_FILE = ROOT / "ai-news-digest-workflow.json"


class WorkflowValidationTests(unittest.TestCase):
    def test_workflow_json_is_valid_and_sanitized(self):
        raw = WORKFLOW_FILE.read_text(encoding="utf-8")
        self.assertNotIn("gmail.com", raw.lower())
        self.assertNotIn("JvGtxXXB4dWPrjWy", raw)
        self.assertNotIn("ZMm73adu27pZRFAP", raw)

        data = json.loads(raw)
        self.assertIn("nodes", data)
        self.assertIn("connections", data)
        names = {n["name"] for n in data["nodes"]}
        for expected in (
            "Schedule Trigger",
            "RSS Read (AI Business)",
            "RSS Read (TechCrunch)",
            "Merge Feeds",
            "Deduplicate & Normalize Items",
            "Aggregate New Articles",
            "Summarize with Gemini",
            "Validate Summary Output",
            "IF Live Delivery (Not Dry Run)",
            "Send Digest (Gmail)",
            "Dry Run Output Only",
            "Error Trigger",
            "Send Failure Alert (Gmail)",
        ):
            self.assertIn(expected, names)

        # Verify every connection target exists in nodes
        for src, outputs in data["connections"].items():
            self.assertIn(src, names)
            for branches in outputs.values():
                for group in branches:
                    for edge in group:
                        self.assertIn(edge["node"], names)


if __name__ == "__main__":
    unittest.main()
