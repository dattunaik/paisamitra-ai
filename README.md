# PaisaMitra AI

**Can I spend ₹288 on dinner and still leave ₹50 for the ride home?**

With a ₹1,000 daily limit and ₹200 already spent, the answer is yes. Dinner would leave ₹512. The most you could spend while protecting ₹50 is ₹750.

PaisaMitra is a voice-first daily budget prototype for the **Save More Money** track of the Sarvam Year-End Hackathon. Speak in one of 11 supported languages, correct the expense list, then try a purchase before committing to it.

![Purchase preview using fictional expenses](docs/before-spending.png)

## Try it locally

Use Python 3.11 and PowerShell from the repository root.

```powershell
py -3.11 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m unittest discover -s tests -v
.\venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open [PaisaMitra](http://127.0.0.1:8000). Choose **Try local example** and **Check remaining money**. The ₹700 sample leaves ₹300. In **Before you spend**, enter ₹350 and keep ₹50 aside. The purchase exceeds the daily limit by ₹50. Change it to ₹250 to leave exactly ₹50. Both previews keep the original ₹300 available. This path needs no API key.

## Try voice

Copy .env.example to .env if the latter is missing. Set SARVAM_API_KEY privately, restart the server and allow microphone access. Use fictional data. Stopping a recording sends audio to Sarvam. Extraction sends text. Live requests may consume credits.

> నిన్న అమెజాన్ లో 500 స్పెండ్ చేశాను. టుడే లంచ్ కి 150 అండ్ పెట్రోల్ కి దోసో స్పెండ్ చేశాను.

Review the transcript, confirm suggested substitutions and verify each day and amount. Yesterday’s Amazon purchase stays visible. Only lunch and petrol count today. With a ₹1,000 limit the expected remainder is ₹650. If a price is unclear, enter it manually.

## How it works

| Stage | Implementation |
|---|---|
| Voice | Browser MediaRecorder captures up to 20 seconds. Sarvam Saaras v4 transcribes the clip. |
| Interpretation | Selected number phrases get a confirmation step. Sarvam 105B Conversations extracts expense rows. |
| Review | FastAPI and Pydantic validate the edited rows. Decimal arithmetic counts Today only. |
| Preview | The spending cap is the available amount minus the chosen reserve, floored at zero. A preview never adds a transaction. |

The reserve is a planning target. No money moves. Guests preview only. Signed-in users can explicitly save to a local SQLite journal. Refresh discards drafts. There is no bank connection. Day labels and amounts can be wrong, so check them before calculating.

[Day 1 log](docs/build-log/README.md) · [Local example](docs/local-example.png) · [API explorer](http://127.0.0.1:8000/docs) · [Lucide license](web/LUCIDE-LICENSE.txt)

## Day 2 · A journal that remembers

Choose **Sign in or join**, enter a local demo name and a unique demo password of 12–128 characters, and select **Create account**. Add only new purchases. Check the amounts and days, then **Confirm and save**. The daily limit is saved with the batch. Open **Saved expenses** to delete a mistaken entry and enter a corrected one. The default limit carries forward each day. Only today's confirmed expenses count against it.

![Local journal example](docs/journal.png)

[December 26 build notes and limitations](docs/build-log/2026-12-26.md)

## Spending dashboard

Sign in and open **Spending dashboard**. Tap a bar for the day's total. Choose a category and adjust the reduction slider to model a change in spending. **Saved expenses** lets you find, correct and delete entries. [Calculation and test guide](docs/build-log/2026-12-26-dashboard.md)

![Dashboard with sample spending](docs/insights.png)

## Voice Coach

Sign in, choose an answer language and tap a quick topic. Ask by text or record a question, review the transcript and choose Ask. Hear with Bulbul requests spoken playback. [Capabilities, privacy and test steps](docs/build-log/2026-12-26-coach.md)

![Sample account with ₹300 remaining](docs/coach.png)

## Day 3 · Receipts and savings goals

Sign in, open Add expense and expand Scan a receipt. Try sample total creates a fixed ₹315 draft offline. For a live scan select a fictional INR receipt (JPG or PNG up to 4 MiB) and choose Scan receipt. Sarvam Document AI access and credits are required. Verify the merchant and amount, choose the day, check the balance and confirm once.

In Planning, expand Set a savings goal. Apply reserve divides the remaining goal by days left and rounds up to the next paise. Check a purchase to see its impact. This temporary preview does not transfer funds or track progress across sessions.

[Implementation and checks](docs/build-log/2026-12-27.md)

## Day 3 · Multilingual Voice Coach

Add expense and Voice Coach offer English, Telugu, Hindi, Tamil, Kannada, Malayalam, Marathi, Bengali, Gujarati, Punjabi and Odia. Dashboard navigation remains in English. Use fictional data.

Sign in, choose Tamil in Voice Coach and select Today’s balance. Compare with English shows the source summary. Hear with Bulbul requests audio. [Language checks and privacy](docs/build-log/2026-12-27-languages.md)

## Day 3 · Dashboard

Sign in to see confirmed spending. Select a day in the activity chart to see its amount and entry count. Switch between Line and Bars for the same seven days. The ring shows the share of the leading category. Available today is the remaining daily budget, not a bank balance.

[Dashboard notes](docs/build-log/2026-12-27-dashboard.md)
