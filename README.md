# PaisaMitra 4.0 · Investor preview

**Can Kabir spend ₹11,000 on a phone before payday?** His lowest projected balance is ₹12,500. Keeping ₹5,000 protected leaves ₹7,500 for a purchase, a ₹3,500 shortfall.

**Developer** Dattu Naik Mudavath · Senior Data Scientist

![Kabir’s fictional payday forecast](docs/Overview4.png)

## Try it on Windows

Extract into a new folder. Python 3.11 and internet for the first dependency installation are required.

```powershell
.\Start-Demo.cmd
```

Open the printed local URL in a private window. Under **Young professional**, open **Kabir**. Six isolated fictional profiles each start with 426 purchases across 183 days. Choose Switch demo for a fresh sample. Sample sessions last one hour.

1. Compare the phone at ₹11,000. Change the price to ₹2,000 and save a comparison. The forecast stays at ₹7,500.
2. Review and confirm the reservation. The new purchase ceiling is ₹5,500. No funds move.
3. In Ask Mitra, try “Salary 10 days late” and “I spent 500 on petrol”. Only confirm the expense if it belongs in the journal. Local commands use rules and explicit review.
4. Open **My money** for six months of spending, accounts, income, goals, category budgets, subscriptions and debt balances. Select a group to edit its entries. Reusing a name within a group updates it. Print the visible report to PDF through your browser.
5. Try **Create a local account** in a fresh browser session. Start a budget, compare a one-off purchase or explore recorded totals without a pay cycle.

![Money overview](docs/Money4.png)

## What counts in a forecast

My money records are user-entered snapshots. They never silently adjust the forecast. Schedule bills and income in Calendar and confirm opening funds in Budget setup. Add a goal to the forecast if it should protect cash. Savings goals retains a single daily coaching target. The monthly chart covers the current partial month and five preceding calendar months.

## Operation and limits

- Bootstrap, HTML, CSS, JavaScript, FastAPI and SQLite. The demo uses a separate exhibition database with external services disabled.
- For optional Sarvam calls and Razorpay test orders run Start-PaisaMitra.cmd separately. See [configuration notes](docs/LOCAL-3.md). Use fictional details only. No live subscriptions, bank transfers or automatic payments.
- Run tests with `python -m unittest discover -s tests`. Use the current directory as the project root. Keep .env and private_data outside source control.
- Hide amounts blurs the current workspace visually only. It is not a security boundary. Use fictional information in presentations.
- Update-Project.py is optional for a clean modular 2.0 checkout. Back up your local journal first. Standalone previews require no updater.

## Historical documentation

The following notes and screenshots describe earlier builds. Use the current instructions above for this preview.
The 3.0 decision centre reserves funds across purchases. Legacy 2.0 comparisons remain hypothetical. The following guide documents the earlier workflows.

---

<div align="center">
  <h1>PaisaMitra AI · 2.0 preview</h1>
  <p><strong>Voice-first budgeting for India</strong><br>
  Speak an expense. Check what’s left. See whether your next purchase fits your savings goal.</p>
  <p>
    <a href="#quick-start"><strong>Run the demo</strong></a> &nbsp; · &nbsp;
    <a href="#the-dinner-test">Try a purchase</a> &nbsp; · &nbsp;
    <a href="#voice-and-language">Sarvam AI</a> &nbsp; · &nbsp;
    <a href="#architecture">Architecture</a> &nbsp; · &nbsp;
    <a href="docs/PILOT.md">Deployment</a>
  </p>
</div>

## Can the weekend trip wait?

With ₹18,000 on hand, a ₹5,000 trip looks affordable. Rent and ten days of essentials would leave nothing for emergencies. Protect ₹2,000 and the trip ceiling drops to **₹3,000**. Add an electricity bill of ₹600 and it falls to **₹2,400**.

Run `Start-PaisaMitra.cmd` and choose **Try the ₹5,000 trip challenge**. Approve the smaller comparison, then add the bill under **Calendar**. **Activity** keeps the original decision visible for review.

[![Payday projection and adjustable trip comparison](docs/Payday.png)](docs/Payday.png)

[Preview guide and limits](docs/RELEASE-2.md) · [Full proposed roadmap](docs/ROADMAP.md)

## Daily dashboard

[![PaisaMitra sample dashboard showing ₹1,210 available today, seven days of spending and a category breakdown](docs/Overview-Desktop.png)](docs/Overview-Desktop.png)

<p align="center">
  <a href="docs/Home.png">Homepage</a> &nbsp; · &nbsp;
  <a href="docs/Overview-Mobile.png">Mobile dashboard</a> &nbsp; · &nbsp;
  <a href="docs/Goals.png">Savings assistant</a> &nbsp; · &nbsp;
  <a href="docs/sample-expenses.png">Expense history</a>
</p>

**Can I spend ₹1,000 on dinner and still save ₹250 today?**

With ₹1,210 left in today’s budget, dinner would leave ₹210. That’s ₹40 short. PaisaMitra shows you that **₹960** is the most you can spend while keeping the reserve intact. You can try another amount without adding a transaction.

Built for the **Save More Money** track of the **Sarvam Year-End Hackathon 2026**. The local demo includes 120 fictional transactions across 30 days. You can explore it without a Sarvam key or a bank connection.

## Quick start

Install Git and Python 3.11. If you already have the repository, open its root folder and skip the clone step.

```sh
git clone https://github.com/dattunaik/paisamitra-ai.git
cd paisamitra-ai
```

**Windows PowerShell**

```powershell
.\Start-PaisaMitra.cmd
```

The launcher prepares the virtual environment, installs dependencies, runs the tests and opens the app in your browser. It tries port 8000 first and prints the address it uses.

<details>
<summary><strong>macOS or Linux</strong></summary>

```sh
python3.11 -m venv venv
./venv/bin/python -m pip install -r requirements.txt
./venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open [PaisaMitra locally](http://127.0.0.1:8000/). Press Ctrl+C in the terminal to stop the server.

</details>

Choose **Explore demo** on the homepage. If you’re already signed in, use a private browser window to keep your current session open. The sample account expires after one hour. The next demo launch clears expired samples.

## The dinner test

1. **Overview** — Check the ₹2,000 daily limit and ₹790 spent today. Select a day on the chart to see its total and entry count.
2. **Voice Coach** — Choose English and **Last 7 days**. The sample shows ₹7,268 spent, with Food leading at ₹1,905.
3. **Goals** — Name your goal, enter ₹3,000 as the target and ₹500 already saved. Keep the default deadline of ten days including today. Select **Build my plan**.
4. **Check a purchase** — The assistant calculates a ₹250 daily reserve. Enter ₹1,000, then try the suggested price or compare another amount.

| Dinner price | Left after dinner | Compared with the ₹250 reserve |
| ---: | ---: | --- |
| ₹1,000 | ₹210 | ₹40 short |
| **₹960** | **₹250** | **Exactly on target** |
| ₹800 | ₹410 | ₹160 to spare |

[![Savings assistant showing a ₹3,000 goal, ₹500 saved and a daily reserve of ₹250](docs/Goals.png)](docs/Goals.png)

**What gets saved?** Building a plan is a preview. **Approve and save goal** stores one goal per account. Update the amount saved as you make progress. Purchase previews never write expenses or transfer money.

## Everyday workflows

| Task | How it works |
| --- | --- |
| Record spending | Speak a short note, type a statement or add rows manually. Review the amount and day before confirming. |
| Scan a receipt | Upload a fictional INR receipt or choose **Try sample total** for a ₹315 café draft. Check the merchant and total before saving. |
| Review spending | Switch between line and bar charts, inspect category shares, search expenses and correct individual entries. |
| Plan ahead | Compare two seven-day periods, flag possible repeat entries and model reductions in flexible categories. |
| Manage your account | Change the daily limit, export the journal as CSV or delete the account under **Expenses**. |

The savings assistant divides the remaining goal by the days left and rounds **up** to the nearest paise. For up to seven days, it models cuts of up to 20% of the last week’s spending in Shopping, Food and Other. It shows any gap those cuts would leave. You decide which changes to make.

## Voice and language

**10 Indian languages plus English** — Bengali, Gujarati, Hindi, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil and Telugu. The interface uses English.

Try a mixed-language expense note with live services configured.

> నిన్న అమెజాన్ లో 500 స్పెండ్ చేశాను. టుడే లంచ్ కి 150 అండ్ పెట్రోల్ కి దోసో స్పెండ్ చేశాను.

The speaker spent ₹500 on Amazon yesterday, then ₹150 on lunch and ₹200 on petrol today. Check the suggested interpretation of **దోసో** before confirming. With a ₹1,000 limit and no other spending today, the expected remainder is **₹650**.

### Sarvam integrations

| Service | Purpose | Data sent to Sarvam |
| --- | --- | --- |
| Saaras v4 | Transcribe a voice note or question | Recorded audio |
| Sarvam 105B Conversations | Extract draft expenses or identify a question’s topic | Statement or question text |
| Document AI | Read the merchant and final receipt total | Receipt image |
| Mayura v1 | Translate summary labels | Fixed labels and category names |
| Bulbul v3 | Read a summary aloud | Answer text, including amounts |

English, Hindi and Telugu quick answers use local templates. For the other eight languages, **Compare with English** shows the source summary. The application calculates the amounts locally.

<details>
<summary><strong>Enable live services</strong></summary>

Stop the server. Copy the example configuration only if the root `.env` file is missing.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

Set `SARVAM_API_KEY` privately, save the file and restart the app. Allow microphone access for voice capture. Live requests may consume credits and require model access. Hosted pilot accounts also need an operator grant.

</details>

## Architecture

The browser collects drafts. FastAPI validates the reviewed entries and calculates the totals. SQLite stores confirmed expenses as integer paise. The journal uses IST calendar days and rejects stale saves when the account changes or a new day begins.

| Layer | Implementation |
| --- | --- |
| Interface | [Homepage](frontend/home.html) · [Workspace](frontend/index.html) · [JavaScript modules](frontend/js) |
| API | [FastAPI routes and budget arithmetic](backend/main.py) · [Request controls](backend/guard.py) |
| Services | [Voice Coach](backend/services/coach.py) · [Receipt extraction](backend/services/receipts.py) · [Savings planner](backend/services/planner.py) |
| Storage | [Account sessions and SQLite journal](backend/database/journal.py) · [Backup and access tools](manage.py) |
| Delivery | [Dockerfile](Dockerfile) · [GitHub Actions](.github/workflows/check.yml) · [Module map](docs/modules.md) |

### Verification

With the project virtual environment active, run the following from the repository root.

```sh
python -m pip check
python -m unittest discover -s tests -v
```

The December 28 build passed **83 automated tests** covering budget arithmetic, account isolation, multilingual routing, receipt handling, goal approval and CSV exports. External services are simulated in the suite. Live transcription, translation and pronunciation need separate checks.

### Pilot and privacy

Use fictional data for evaluation. **Available today** reflects a spending limit, not a bank balance. Keep `.env`, `private_data/`, exports, receipts and backups out of Git. The local launcher is for loopback use. The Plus price on the homepage is a proposal. Billing is disabled.

Read the [pilot operations guide](docs/PILOT.md) before hosting the app. It covers HTTPS, live-service permissions, persistent storage, backup and recovery, and remaining commercial launch requirements.

---

**Build journal** &nbsp; [Voice capture](docs/build-log/README.md) · [Expense journal](docs/build-log/2026-12-26.md) · [Multilingual coaching](docs/build-log/2026-12-27-languages.md) · [Savings assistant](docs/build-log/2026-12-28.md)

**Credits** &nbsp; [Lucide](frontend/LUCIDE-LICENSE.txt) · [Manrope](frontend/fonts/manrope.txt) · [DM Serif Display](frontend/fonts/serif.txt)
