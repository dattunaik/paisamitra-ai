![PaisaMitra AI • Voice-first budgeting for the Save More Money track](docs/paisamitra.svg)

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#try-a-purchase">Try a purchase</a> ·
  <a href="#sarvam-integrations">Sarvam integrations</a> ·
  <a href="#verification">Tests</a> ·
  <a href="#build-journal">Build journal</a>
</p>

## Day 4 · Product preview

[Landing page](docs/Home.png) · [Savings assistant](docs/Goals.png) · [Architecture](docs/modules.md) · [Pilot deployment](docs/PILOT.md) · [Day 4 walkthrough](docs/build-log/2026-12-28.md)

On Windows with Python 3.11, run **Start-Day4.cmd**. Click **Explore demo** to open a fictional account. Try **Goals** to preview a daily reserve. Only approval saves the goal. In **Expenses**, download your CSV or change the daily limit. The Plus price is illustrative and no billing is active.

**Can I spend ₹400 on dinner and still put ₹250 aside today?**

With a ₹1,000 daily limit and ₹315 already spent, dinner would leave **₹285**. That covers the reserve with ₹35 to spare. PaisaMitra lets you try a different price before you decide.

![Desktop overview with ₹1,210 available, seven days of spending and a category split](docs/Overview-Desktop.png)

[Mobile overview](docs/Overview-Mobile.png) · [Purchase simulator](docs/planning.png) · Screenshots use fictional data.

## Quick start

Run these commands in Windows PowerShell with Git and Python 3.11 installed. If you already have the repository, start in its root and skip the first two lines.

```powershell
git clone https://github.com/dattunaik/paisamitra-ai.git
Set-Location paisamitra-ai
py -3.11 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open [PaisaMitra](http://127.0.0.1:8000/). For a first run without an API key, choose **Try a guest calculation**, **Try local example**, then **Check remaining money**. The ₹700 sample leaves ₹300 of the default ₹1,000 limit.

## Explore a sample month

Run `python -m demo.run` in the activated environment. Open http://127.0.0.1:8010 in a private window and sign in as `mitra_demo` with the temporary password printed in your terminal. Keep the terminal out of screenshots. The demo generates 120 fictional expenses over 30 days and uses a separate temporary database. Stop with Ctrl+C to discard changes. Voice and live scans can still use API credits. The overview screenshots use this dataset. The purchase example uses a separate fresh account.

[Sample expense history](docs/sample-expenses.png)

## Try a purchase

1. Choose **Sign in or join** and create a fresh local demo account with a unique password of 12–128 characters.
2. Open **Add expense → Scan a receipt → Try sample total**. The offline sample creates a ₹315 draft. Select **Today**, check the ₹1,000 limit and confirm once.
3. Open **Planning → Set a savings goal**. Enter ₹3,000 as the target, ₹500 already saved and 10 days left. **Apply reserve** sets aside ₹250 in the preview.
4. Check a ₹400 purchase. Then change the price to ₹450. The second preview leaves ₹235, which falls ₹15 short of the reserve. Neither preview changes the journal.

![Planning with a ₹250 reserve and ₹400 proposed purchase](docs/planning.png)

The simulator rounds the daily reserve up to the nearest paise. A goal is temporary. The app does not move money or connect to a bank.

## Sarvam integrations

Stop the server with Ctrl+C. Create a local configuration file only if it is missing.

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

Set `SARVAM_API_KEY` in that file, save it and restart Uvicorn. Allow microphone access for recording. Live requests may consume credits.

| Product | What it does | What leaves the device |
| --- | --- | --- |
| Saaras v4 | Transcribes an expense note or question | Recorded audio |
| Sarvam 105B Conversations | Extracts expense drafts and classifies spending questions | Statement or question text |
| Document AI | Reads the merchant and final INR total | Receipt image |
| Mayura v1 | Translates summary labels for eight additional languages | Fixed labels and category names |
| Bulbul v3 | Reads the answer aloud | Summary text, including amounts |

**Language options** include Telugu, Hindi, Tamil, Kannada, Malayalam, Marathi, Bengali, Gujarati, Punjabi, Odia and English. Navigation stays in English. English, Telugu and Hindi quick replies use local templates. For other languages, use **Compare with English** to check the answer. If translation fails, the app marks the English fallback.

### Try mixed speech

> నిన్న అమెజాన్ లో 500 స్పెండ్ చేశాను. టుడే లంచ్ కి 150 అండ్ పెట్రోల్ కి దోసో స్పెండ్ చేశాను.

The speaker spent ₹500 yesterday and ₹350 today. Check that the petrol amount is ₹200 and the day labels are correct. With no other recorded expenses today, the ₹1,000 limit leaves ₹650. Edit any transcription errors before confirming.

## How the numbers work

| Component | Responsibility |
| --- | --- |
| [Browser interface](frontend/index.html) | Capture voice or receipts, review drafts and explore the charts |
| [FastAPI](backend/main.py) | Validate inputs and calculate daily spending and purchase previews |
| [Journal](backend/database/journal.py) | Store account-specific confirmed expenses as integer paise in SQLite |
| [Receipt reader](backend/services/receipts.py) | Request the final total and return an editable draft |
| [Voice Coach](backend/services/coach.py) | Calculate summaries from confirmed expenses and request translation or speech |

The dashboard uses IST calendar dates. **Available today** is the daily limit minus confirmed spending today. The activity chart covers seven days including today. The ring shows the largest category’s share over that period. Select a day to see its amount and entry count.

**Local prototype.** Use fictional data. Guests can preview expenses. Saving requires a local account and explicit confirmation. Refreshing clears drafts. Keep `.env`, `private_data/`, backups and personal receipts out of Git. Check amounts, dates and categories yourself. The demo is intended for loopback use.

## Verification

```powershell
.\venv\Scripts\python.exe -m pip check
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

The Day 4 suite contains 83 tests covering calculations, access boundaries, receipt handling and multilingual routing. Tests simulate external calls. Live translation and pronunciation still need checks with fluent speakers. Explore the [local API documentation](http://127.0.0.1:8000/docs) while the server is running.

## Build journal

| Date | Milestones |
| --- | --- |
| 25 Dec 2026 | [Mixed-language expenses](docs/build-log/2026-12-25.md) · [Purchase preview](docs/build-log/2026-12-25-preview.md) |
| 26 Dec 2026 | [Local journal](docs/build-log/2026-12-26.md) · [Analytics](docs/build-log/2026-12-26-dashboard.md) · [Voice Coach](docs/build-log/2026-12-26-coach.md) |
| 27 Dec 2026 | [Receipts and goals](docs/build-log/2026-12-27.md) · [Language checks](docs/build-log/2026-12-27-languages.md) · [Dashboard](docs/build-log/2026-12-27-dashboard.md) |

[Lucide icon license](frontend/LUCIDE-LICENSE.txt)

## Project structure

[Module map and development commands](docs/modules.md)
