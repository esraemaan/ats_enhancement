import io
import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch
from ats_enhancement.utils.ai_service import (
    benchmark_pipeline,
    extract_text_from_resume,
    generate_summary,
)

class TestAIService(unittest.TestCase):
    def test_extract_text_edge_cases_never_raise(self):
        self.assertEqual(extract_text_from_resume(""), "")
        self.assertEqual(extract_text_from_resume(None), "")
        self.assertEqual(extract_text_from_resume("/nonexistent/resume.pdf"), "")

    def test_extract_text_from_local_file_and_corrupt_bytes(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as tmp:
            tmp.write(b"Python and Frappe Engineer with 3 years experience")
            tmp_path = tmp.name

        try:
            extracted = extract_text_from_resume(tmp_path)
            self.assertIn("Python and Frappe Engineer", extracted)
        finally:
            os.remove(tmp_path)

    def test_generate_summary_edge_cases_return_fallback(self):
        self.assertEqual(generate_summary(""), "AI summary unavailable")
        self.assertEqual(generate_summary("   "), "AI summary unavailable")
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(generate_summary("Valid resume text", api_key=None), "AI summary unavailable")

    @patch("urllib.request.urlopen")
    def test_generate_summary_happy_path_and_network_error(self, mock_urlopen):
        mock_resp = MagicMock()
        mock_resp.read.return_value = json.dumps({
            "choices": [{"message": {"content": "Experienced Python/Frappe engineer."}}]
        }).encode("utf-8")
        mock_resp.__enter__.return_value = mock_resp
        mock_urlopen.return_value = mock_resp

        result = generate_summary("Resume text", api_key="test-key")
        self.assertEqual(result, "Experienced Python/Frappe engineer.")

        mock_urlopen.side_effect = TimeoutError("Groq API timed out")
        fallback = generate_summary("Resume text", api_key="test-key")
        self.assertEqual(fallback, "AI summary unavailable")

    @patch("urllib.request.urlopen")
    def test_benchmark_pipeline_metrics(self, mock_urlopen):
        mock_resp = MagicMock()
        mock_resp.read.return_value = json.dumps({
            "choices": [{"message": {"content": "Strong backend profile."}}]
        }).encode("utf-8")
        mock_resp.__enter__.return_value = mock_resp
        mock_urlopen.return_value = mock_resp

        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as tmp:
            tmp.write(b"Senior Python Developer")
            tmp_path = tmp.name

        try:
            metrics = benchmark_pipeline(tmp_path, api_key="test-key")
            self.assertIn("parse_seconds", metrics)
            self.assertIn("ai_seconds", metrics)
            self.assertEqual(metrics["summary"], "Strong backend profile.")
        finally:
            os.remove(tmp_path)
