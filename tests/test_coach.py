import base64
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.database import journal
from backend.services import coach
from backend.main import app

DATA=dict(date="2026-12-26",spent="700.00",left="300.00",items=[
    dict(day="2026-12-26",amount="500.00",category="Transport"),
    dict(day="2026-12-26",amount="200.00",category="Food"),
    dict(day="2026-12-19",amount="800.00",category="Food"),
    dict(day="2026-11-30",amount="900.00",category="Bills")])


class Coach(unittest.TestCase):
    def test_week(self):
        self.assertIn("₹700.00",coach.answer(DATA,"week","en-IN"))

    def test_month(self):
        self.assertIn("ఆహారం",coach.answer(DATA,"month","te-IN"))
        self.assertIn("₹1500.00",coach.answer(DATA,"month","te-IN"))

    def test_hindi(self):
        self.assertIn("₹300.00",coach.answer(DATA,"today","hi-IN"))

    def test_over(self):
        self.assertIn("over budget",coach.answer(dict(DATA,left="-25"),"today","en-IN"))

    def test_no_rows(self):
        self.assertIn("no expenses",coach.answer(dict(DATA,items=[]),"week","en-IN"))

    def test_tie(self):
        rows=[dict(x,amount="200") for x in DATA["items"][:2]]
        self.assertIn("Food, Transport",coach.answer(dict(DATA,items=rows),"week","en-IN"))


class CoachApi(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        mock=patch.object(journal,"DB",Path(tmp.name)/"journal.db")
        mock.start()
        self.addCleanup(mock.stop)
        self.c=TestClient(app,headers={"X-Paisa":"1"})
        self.c.post("/journal/access",json=dict(name="test_user",password="test-password-123",mode="register"))
        self.data=dict(version=self.c.get("/journal").json()["version"],language="en-IN",topic="today")

    def ask(self,**changes):
        return self.c.post("/journal/coach",json={**self.data,**changes})

    def test_auth(self):
        self.c.post("/journal/logout")
        self.assertEqual(self.ask().status_code,401)

    def test_version(self):
        self.assertEqual(self.ask(version="old").status_code,409)

    @patch("backend.main.sarvam")
    def test_local(self,mock):
        self.assertEqual(self.ask().status_code,200)
        mock.assert_not_called()

    @patch("backend.main.sarvam")
    def test_audio(self,mock):
        sample=base64.b64encode(b"RIFF0000WAVE"+bytes(40)).decode()
        mock.return_value={"audios":[sample]}
        self.assertEqual(self.ask(speak=True).json()["audio"],sample)
        self.assertEqual(mock.call_args.kwargs["json"]["model"],"bulbul:v3")

    @patch("backend.main.sarvam")
    def test_bad_audio(self,mock):
        mock.return_value={"audios":[]}
        self.assertEqual(self.ask(speak=True).status_code,502)

    @patch("backend.main.sarvam")
    def test_question(self,mock):
        mock.return_value={"choices":[{"message":{"content":"month"}}]}
        self.assertEqual(self.ask(topic="ask",question="This month?").json()["topic"],"month")
        self.assertNotIn("test_user",str(mock.call_args))
        mock.return_value={"choices":[{"message":{"content":"unknown"}}]}
        self.assertEqual(self.ask(topic="ask",question="Weather?").status_code,422)
