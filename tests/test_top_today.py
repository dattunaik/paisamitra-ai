import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile
from fastapi.testclient import TestClient
from backend.main import app
from backend.services import coach
from backend.database import journal


class TodayCategory(unittest.TestCase):
    def test_languages(self):
        for question in ["ఈరోజు నేను ఎక్కువగా దేనికి ఖర్చు చేశాను?",
                         "आज मैंने सबसे ज्यादा किस पर खर्च किया?",
                         "Where did I spend the most today?"]:
            self.assertTrue(coach.local_top(question))
        self.assertFalse(coach.local_top("How much is left today?"))

    def test_no_today(self):
        data=dict(date="2026-12-26",items=[dict(day="2026-12-25",category="Shopping",amount="900")])
        self.assertIn("no expenses",coach.answer(data,"top_today","en-IN"))

    def test_tie(self):
        data=dict(date="2026-12-26",items=[dict(day="2026-12-26",category=c,amount="100") for c in ["Food","Bills"]])
        self.assertIn("Bills, Food",coach.answer(data,"top_today","en-IN"))

    @patch("backend.main.sarvam")
    def test_reported_transcript(self,provider):
        with tempfile.TemporaryDirectory() as folder, patch.object(journal,"DB",Path(folder)/"test.db"):
            c=TestClient(app,headers={"X-Paisa":"1"})
            c.post("/journal/access",json=dict(name="demo",password="test-only-1234",mode="register"))
            def version():
                return c.get("/journal").json()["version"]
            rows=[dict(label=x,rupees=y,day=d) for x,y,d in [
                ("Lunch",600,"today"),("Tea",500,"today"),("Petrol",900,"today"),("Amazon",3000,"yesterday")]]
            c.post("/journal/confirm",json=dict(version=version(),limit=1000,entries=rows)).raise_for_status()
            payload=dict(version=version(),language="en-IN",topic="ask",question="Eeroju eco kharchu ekkada ayindi?")
            r=c.post("/journal/coach",json=payload).json()
            self.assertEqual(r["topic"],"top_today")
            self.assertIn("₹1100.00 (Food)",r["text"])
            self.assertIn("₹2000.00",r["text"])
            provider.assert_not_called()
            provider.return_value={"choices":[{"message":{"content":"top_today"}}]}
            payload.update(question="Largest category for today?",language="te-IN")
            self.assertIn("ఆహారం",c.post("/journal/coach",json=payload).json()["text"])
