import base64
import tempfile
import unittest
from pathlib import Path
from typing import get_args
from unittest.mock import patch
from fastapi.testclient import TestClient
from fastapi import HTTPException
from backend.services import coach
from backend.database import journal
from backend.main import app

LANGS = get_args(coach.Language)


class Languages(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        db = patch.object(journal, "DB", Path(folder.name)/"demo.db")
        db.start()
        self.addCleanup(db.stop)
        self.addCleanup(coach.translate_label.cache_clear)
        self.client = TestClient(app, headers={"X-Paisa":"1"})
        self.client.post("/journal/access", json=dict(name="sample", password="sample-password-123",mode="register")).raise_for_status()
        self.version = self.client.get("/journal").json()["version"]

    def ask(self, language, topic="today", speak=False):
        return self.client.post("/journal/coach", json=dict(version=self.version, language=language, topic=topic, speak=speak))

    @patch("backend.main.sarvam")
    def test_audio_languages(self, api):
        audio = base64.b64encode(b"RIFF0000WAVE"+bytes(48)).decode()
        api.return_value = dict(translated_text="खर्च", audios=[audio])
        self.assertEqual(len(LANGS), 11)
        for lang in LANGS:
            self.assertEqual(self.ask(lang, speak=True).json()["audio"], audio)
            self.assertEqual(api.call_args.kwargs["json"]["language_code"], lang)

    @patch("backend.main.sarvam")
    def test_transcription(self, api):
        api.return_value = {"transcript":"test"}
        for lang in (*LANGS,"unknown"):
            r = self.client.post("/transcribe", data={"language":lang}, files={"file":("a.webm",b"data","audio/webm")})
            self.assertEqual(r.status_code, 200)
            self.assertEqual(api.call_args.kwargs["data"]["language_code"], lang)

    @patch("backend.main.sarvam")
    def test_invalid(self, api):
        self.assertEqual(self.ask("xx-IN").status_code,422)
        api.assert_not_called()

    @patch("backend.main.sarvam")
    def test_local(self, api):
        for lang in LANGS[:3]:
            self.assertEqual(self.ask(lang).status_code,200)
        api.assert_not_called()

    @patch("backend.main.sarvam")
    def test_translate(self, api):
        api.return_value = {"translated_text":"செலவு"}
        for lang in LANGS[3:]:
            data = self.ask(lang).json()
            self.assertIn("₹0.00",data["text"])
            self.assertIn("english",data)
            self.assertEqual(api.call_args.kwargs["json"]["target_language_code"],lang)
            self.assertEqual(api.call_args.args[0],"translate")

    @patch("backend.main.sarvam")
    def test_fallback(self, api):
        api.side_effect = HTTPException(503,"unavailable")
        self.assertTrue(self.ask("ta-IN").json()["fallback"])
        self.assertEqual(self.ask("ta-IN",speak=True).status_code,503)

    @patch("backend.main.sarvam")
    def test_bad_number(self, api):
        api.return_value = {"translated_text":"₹999"}
        self.assertTrue(self.ask("bn-IN").json()["fallback"])

    @patch("backend.main.sarvam")
    def test_tie_and_privacy(self, api):
        api.return_value = {"translated_text":"खर्च"}
        data = {"date":"2026-12-27","items":[dict(day="2026-12-27",category=k,amount="315.25",label="private") for k in ("Food","Transport")]}
        for topic in ("top_today","week","month"):
            result = coach.answer(data,topic,"mr-IN",api)
            self.assertIn("₹630.50",result)
            self.assertIn("₹315.25",result)
        for call in api.call_args_list:
            self.assertNotRegex(call.kwargs["json"]["input"],r"private|₹|\d")

    @patch("backend.main.sarvam")
    def test_cache(self, api):
        api.return_value = {"translated_text":"செலவு"}
        self.ask("ta-IN")
        self.ask("ta-IN")
        self.assertEqual(api.call_count,2)

    @patch("backend.main.sarvam")
    def test_kannada_total_english_reply(self, api):
        self.client.post("/journal/confirm", json=dict(version=self.version, limit=1000,
            entries=[dict(label="Mitra Cafe", rupees="315", day="today")])).raise_for_status()
        version = self.client.get("/journal").json()["version"]
        result = self.client.post("/journal/coach", json=dict(version=version, topic="ask",
            language="en-IN", question="ಇಂದು ನಾನು ಎಷ್ಟು ಖರ್ಚು ಮಾಡಿದೆ?")).json()
        self.assertEqual(result["topic"], "today")
        self.assertIn("₹315.00", result["text"])
        self.assertIn("₹685.00", result["text"])
        api.assert_not_called()

    @patch("backend.main.sarvam")
    def test_kannada_total_native_reply(self, api):
        api.return_value = {"translated_text":"ಖರ್ಚು"}
        result = self.client.post("/journal/coach", json=dict(version=self.version, topic="ask",
            language="kn-IN", question="  ಇಂದು ನಾನು  ಎಷ್ಟು ಖರ್ಚು ಮಾಡಿದೆ ?  ")).json()
        self.assertEqual(result["topic"], "today")
        self.assertIn("ಖರ್ಚು", result["text"])
        self.assertTrue(all(call.args[0]=="translate" for call in api.call_args_list))

    def test_daily_scope(self):
        for text in ["ಇಂದು ನಾನು ಯಾವುದಕ್ಕೆ ಹೆಚ್ಚು ಖರ್ಚು ಮಾಡಿದೆ?", "How much did I spend today on food?", "Yesterday?"]:
            self.assertNotIn(coach.normalize_question(text), coach.DAILY_TOTAL)
