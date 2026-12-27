import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def check(limit, amounts):
    return client.post("/review", json={"limit": limit, "entries": [
        {"label": "Item", "rupees": n} for n in amounts]})


class DayOne(unittest.TestCase):
    def test_home(self):
        self.assertIn("How much is left", client.get("/").text)

    def test_remaining(self):
        self.assertEqual(check(1000, [500, 200]).json(),
                         {"total": "700.00", "difference": "300.00", "status": "remaining"})

    def test_decimal(self):
        self.assertEqual(check("0.30", ["0.10", "0.20"]).json()["status"], "at limit")

    def test_over(self):
        result = check(600, [500, 200]).json()
        self.assertEqual((result["status"], result["difference"]), ("over", "100.00"))

    def test_invalid_amounts(self):
        for n in (None, -20, 0, "2.555"):
            self.assertEqual(check(100, [n]).status_code, 422)

    def test_empty(self):
        self.assertEqual(check(100, []).status_code, 422)

    def test_blank_statement(self):
        self.assertEqual(client.post("/extract", json={"text": " "}).status_code, 422)

    @patch.dict(os.environ, SARVAM_API_KEY="")
    def test_no_key(self):
        self.assertEqual(client.post("/extract", json={"text": "tea 10"}).status_code, 503)

    @patch("backend.main.sarvam")
    def test_transcript(self, provider):
        provider.return_value = {"transcript": "పెట్రోల్ 500"}
        r = client.post("/transcribe", files={"file": ("x.webm", b"sample", "audio/webm")})
        self.assertEqual(r.json()["text"], "పెట్రోల్ 500")
        self.assertEqual(provider.call_args.kwargs["data"]["language_code"], "te-IN")

    @patch("backend.main.sarvam")
    def test_missing_amount(self, provider):
        provider.return_value = {"choices": [{"message": {
            "content": '{"entries":[{"label":"Tea","rupees":null}]}'}}]}
        r = client.post("/extract", json={"text": "tea"})
        self.assertIsNone(r.json()["entries"][0]["rupees"])

    @patch("backend.main.sarvam", return_value={"choices": []})
    def test_unreadable(self, provider):
        self.assertEqual(client.post("/extract", json={"text": "tea"}).status_code, 422)
