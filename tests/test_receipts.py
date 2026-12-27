import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi import HTTPException
from fastapi.testclient import TestClient
from backend.database import journal
from backend.services import receipts
from backend.main import app


class Receipt(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        db = patch.object(journal, "DB", Path(folder.name)/"test.db")
        db.start()
        self.addCleanup(db.stop)
        self.c = TestClient(app, headers={"X-Paisa":"1"})
        self.files = {"file": ("receipt.png", b"\x89PNG\r\n\x1a\n"+bytes(50), "image/png")}
        self.c.post("/journal/access", json=dict(mode="register",name="demo3",password="demo-password-123")).raise_for_status()

    def test_guest(self):
        self.c.cookies.clear()
        self.assertEqual(self.c.post("/receipt",files=self.files).status_code,401)

    def test_action(self):
        self.assertEqual(self.c.post("/receipt",files=self.files,headers={"X-Paisa":"0"}).status_code,403)

    def test_format(self):
        self.assertEqual(self.c.post("/receipt",files={"file":("x.png",b"hello")}).status_code,422)

    def test_size(self):
        with patch.object(receipts,"MAX_BYTES",10):
            self.assertEqual(self.c.post("/receipt",files=self.files).status_code,413)

    def test_currency(self):
        with self.assertRaises(HTTPException):
            receipts.draft({"currency":"USD","total":4})

    def test_unclear(self):
        for n in [None,"",0,-1,0.123,"NaN","200 or 300"]:
            with self.assertRaises(HTTPException):
                receipts.draft({"currency":"INR","total":n})

    @patch.dict("os.environ",SARVAM_API_KEY="dummy")
    def test_job_leaves_book_unchanged(self):
        before = self.c.get("/journal").json()
        results = iter([{"job_id":"demo_1"},{"status":"running"},{"status":"completed"},
                        {"result":{"merchant":"Cafe","total":315.05,"currency":"INR"}}])
        paths = []
        def handle(request):
            paths.append(request.url.path)
            return httpx.Response(200,json=next(results))
        client = httpx.Client(base_url="https://api.sarvam.ai/doc-ai/v1/job/",transport=httpx.MockTransport(handle))
        with patch("backend.services.receipts.httpx.Client",return_value=client), patch("backend.services.receipts.time.sleep"):
            result = self.c.post("/receipt", files=self.files)
        self.assertEqual(result.json(),dict(label="Cafe",rupees="315.05",day="unknown"))
        self.assertEqual(paths,["/doc-ai/v1/job/"+x for x in ("extract","demo_1/status","demo_1/status","demo_1/results")])
        self.assertEqual(before,self.c.get("/journal").json())
