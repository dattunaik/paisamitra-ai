import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi import FastAPI
from fastapi.testclient import TestClient
from backend.database import journal
from backend.guard import install
from backend.services.planner import router


class JudgeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)

        for override in (
            patch.object(journal, "DB", Path(tmp.name) / "test.db"),
            patch.dict(
                os.environ,
                PM_PILOT="1",
                PM_JUDGE_CODE="x"*32,
                PM_DISABLE_LIVE="0",
                PM_JUDGE_UNTIL=str(int(time.time())+600)
            )
        ):
            override.start()
            self.addCleanup(override.stop)

        app = FastAPI()
        install(app)
        app.include_router(router)

        for path in (
            "/transcribe",
            "/extract",
            "/receipt",
            "/journal/coach"
        ):
            app.post(path)(lambda: {"ok": True})

        self.app = app
        self.client = self.sample()

    def sample(self):
        client = TestClient(
            self.app,
            base_url="https://localhost",
            headers={"X-Paisa": "1"}
        )
        self.assertEqual(
            client.post("/journal/sample").status_code, 200
        )
        return client

    def unlock(self, code="x"*32):
        return self.client.post(
            "/judge",
            data={"code": code},
            headers={"origin": "https://localhost"},
            follow_redirects=False
        ).status_code

    def test_isolation(self):
        self.assertEqual(self.unlock("wrong"), 403)
        self.assertEqual(self.client.post("/extract").status_code, 403)
        self.assertEqual(self.unlock(), 303)
        self.assertEqual(self.sample().post("/extract").status_code, 403)

        for path in (
            "/extract", "/transcribe", "/receipt", "/journal/coach"
        ):
            self.assertEqual(
                self.client.post(path, json={"speak": True}).status_code,
                200
            )

        os.environ["PM_JUDGE_UNTIL"] = "0"
        self.assertEqual(self.client.post("/extract").status_code, 403)
        self.assertEqual(self.unlock(), 404)

    def test_limit(self):
        self.assertEqual(self.unlock(), 303)

        for _ in range(12):
            self.assertEqual(
                self.client.post("/extract").status_code, 200
            )

        self.assertEqual(self.unlock(), 429)
        self.assertEqual(self.client.post("/extract").status_code, 429)

        self.assertEqual(
            self.client.post(
                "/journal/coach",
                json={"language": "te-IN", "topic": "today"}
            ).status_code,
            200
        )
