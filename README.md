# PaisaMitra AI

**Can I spend ₹288 on dinner and still leave ₹50 for the ride home?**

With a ₹1,000 daily limit and ₹200 already spent, the answer is yes. Dinner would leave ₹512. The most you could spend while protecting ₹50 is ₹750.

PaisaMitra is a voice-first daily budget prototype for the **Save More Money** track of the Sarvam Year-End Hackathon. Speak in Telugu, Hindi or English, correct the expense list, then try a purchase before committing to it.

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

The reserve is a planning target. No money moves. This local demo has no login, persistent ledger or bank connection. A refresh clears the session. Day labels and amounts can be wrong, so check them before calculating.

[Day 1 log](docs/build-log/README.md) · [Local example](docs/local-example.png) · [API explorer](http://127.0.0.1:8000/docs) · [Lucide license](web/LUCIDE-LICENSE.txt)
