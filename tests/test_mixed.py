import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


class Mixed(unittest.TestCase):
    def test_suggestion(self):
        sentence = "నిన్న అమెజాన్ లో 500 స్పెండ్ చేశాను. టుడే లంచ్ కి 150 అండ్ పెట్రోల్ కి దోసో స్పెండ్ చేశాను."
        result = client.post("/normalize", json={"text": sentence})
        self.assertEqual(result.json()["suggestion"], sentence.replace("దోసో", "200"))

    def test_boundary(self):
        text = "దోసోలు do so दो सौ Do Sau"
        self.assertEqual(client.post("/normalize", json={"text": text}).json()["suggestion"],
                         "దోసోలు do so 200 200")

    def check_day(self, day):
        return client.post("/review", json={"limit": 1000, "entries": [
            {"day": day, "rupees": 500, "label": "Amazon"},
            {"day": "today", "rupees": 150, "label": "Lunch"},
            {"day": "today", "rupees": 200, "label": "Petrol"}]})

    def test_mixed(self):
        self.assertEqual(self.check_day("yesterday").json()["difference"], "650.00")

    def test_unknown(self):
        self.assertEqual(self.check_day("unknown").status_code, 422)

    @patch("backend.main.sarvam")
    def test_missing_day(self, provider):
        provider.return_value = {"choices":[{"message":{"content":
            '{"entries":[{"label":"Lunch","rupees":150}]}'}}]}
        self.assertEqual(client.post("/extract", json={"text":"Lunch 150"}).json()["entries"][0]["day"], "unknown")
