# PaisaMitra · Daily spend check

**If my daily limit is ₹1,000 and I spend ₹500 on petrol and ₹200 on lunch, what is left?**

Speak in Telugu, Hindi or English, check the transcript, review each amount, and compare the expenses with a daily limit. The answer for this example is **₹300 remaining**. This is a single-session prototype for the Save More Money track. No expense history or bank connection is needed.

![Fictional local example, with no cloud calls](docs/local-example.png)

## Quick start on Windows

From the repository root, with Python 3.11 or 3.12 installed, run in PowerShell

```powershell
py -3.11 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m unittest discover -s tests -v
if (!(Test-Path .env)) { Copy-Item .env.example .env }
.\venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open [the local app](http://127.0.0.1:8000/) in Chrome. Choose **Try the local example** and then **Check remaining money**. This path uses a fixed sample and the Python calculator. It makes no Sarvam calls.

## Live voice test

Set SARVAM_API_KEY in your private .env file and restart the server. Choose Telugu, allow the microphone, then record

> ఈరోజు పెట్రోల్ కి 500 రూపాయలు, భోజనానికి 200 రూపాయలు ఖర్చు చేశాను.

Stop, correct the transcript if needed, select **Find expenses with Sarvam**, verify the two amounts and choose **Check remaining money**. You can type a mixed-language statement directly. Do not assume transcription or extraction is error-free.

| Operation | Implementation |
|---|---|
| Record up to 20 seconds | Browser MediaRecorder |
| Transcribe a short clip | Sarvam Saaras v4 |
| Extract a list of expenses | Sarvam 105B Conversations via V2 chat completions |
| Validate and calculate | FastAPI, Pydantic and Python Decimal |

Audio and statements sent for live processing may use credits. The application does not store a ledger. Avoid real personal data. API access, network and credits are required for live calls. Keep this development server on localhost. This prototype lacks public-hosting controls such as authentication and rate limits.

## Reviewing mixed-language notes

Confirm suggested number substitutions before extraction. Cancel to edit the original wording. The phrase list is limited and context matters. Check every amount and day before calculating. Remove unwanted rows. Yesterday and Earlier stay visible but are excluded from today's total. Day labels are relative to this session. Missing amounts and unknown days require manual entry.

[Day 1 progress](docs/build-log/2026-12-25.md) · [Manual checks](docs/CHECKS.md)

An earlier prototype and starter files predate the event. The December 25 log distinguishes the baseline from the changes made during testing.
