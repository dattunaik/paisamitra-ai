"""Temporary judge access for fictional demo accounts."""
import os
import secrets
import time
from contextlib import closing
from fastapi import Request
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse
from backend.database import journal

PAGE = """<!doctype html>
<html>
<head>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PaisaMitra | Judge Access</title>
<style>
body{
font-family:Arial,sans-serif;
background:#f7f6f1;
color:#073431;
margin:10vh auto;
padding:24px;
max-width:480px;
}
main{
background:white;
padding:32px;
border-radius:20px;
box-shadow:0 8px 32px #00000012;
}
input,button{
box-sizing:border-box;
width:100%;
padding:15px;
border-radius:12px;
font-size:16px;
margin:10px 0;
border:1px solid #ccd9d6;
}
button{
background:#ff802f;
color:#073431;
font-weight:bold;
cursor:pointer;
}
p{line-height:1.6}
a{color:#07584c}
</style>
</head>
<body>
<main>
<h1>PaisaMitra</h1>
<h2>Hackathon Judge Access</h2>
<p>First select a fictional profile through
<a href="/">Explore demo</a>.</p>
<form method="post" action="/judge">
<label>Private access code</label>
<input type="password" name="code" required
autocomplete="off" maxlength="128">
<button>Enable live Sarvam services</button>
</form>
<p>Access lasts 20 minutes, with up to 12 live requests.
Use fictional information only. Live requests send data
to Sarvam and may consume credits.</p>
</main>
</body>
</html>"""


def install_judge(app):
    sessions = {}
    remaining = 60

    def enabled():
        try:
            return (
                os.getenv("PM_PILOT") == "1"
                and os.getenv("PM_DISABLE_LIVE") != "1"
                and 32 <= len(os.getenv("PM_JUDGE_CODE", "")) <= 128
                and time.time() < int(os.getenv("PM_JUDGE_UNTIL", "0"))
            )
        except ValueError:
            return False

    def identity(request):
        return journal.fingerprint(
            request.cookies.get(journal.COOKIE, "")
        )

    @app.api_route(
        "/judge",
        methods=["GET", "POST"],
        include_in_schema=False
    )
    async def unlock(request: Request):
        if not enabled() or request.url.scheme != "https":
            return PlainTextResponse(
                "Judge access is closed.", 404
            )

        if request.method == "GET":
            return HTMLResponse(PAGE)

        if request.headers.get("origin") != str(request.base_url).rstrip("/"):
            return PlainTextResponse(
                "Open /judge in the same browser.", 403
            )

        if request.headers.get("content-type") != "application/x-www-form-urlencoded":
            return PlainTextResponse("Use the judge form.", 415)

        size = request.headers.get("content-length", "")

        if not size.isdigit() or len(size) > 4 or int(size) > 512:
            return PlainTextResponse("Invalid form size.", 413)

        code = (await request.form()).get("code", "")

        if not secrets.compare_digest(
            code.encode(),
            os.environ["PM_JUDGE_CODE"].encode()
        ):
            return PlainTextResponse("Incorrect access code.", 403)

        with closing(journal.connect()) as db:
            user = journal.account(db, request)

        if not user or not user["name"].startswith("sample-"):
            return PlainTextResponse(
                "Open Explore demo and select Kabir first.", 403
            )

        key = identity(request)
        now = time.monotonic()

        for old in list(sessions):
            if sessions[old][0] <= now:
                del sessions[old]

        if not remaining or len(sessions) >= 128:
            return PlainTextResponse(
                "Shared judge limit reached.", 429
            )

        sessions.setdefault(key, [now + 1200, 12])

        if not sessions[key][1]:
            return PlainTextResponse(
                "Session limit reached.", 429
            )

        return RedirectResponse("/app?view=coach", 303)

    def consume(request):
        nonlocal remaining

        slot = sessions.get(identity(request))

        if not enabled() or not slot or slot[0] <= time.monotonic():
            return False

        if not remaining or not slot[1]:
            return None

        remaining -= 1
        slot[1] -= 1
        return True

    return consume
