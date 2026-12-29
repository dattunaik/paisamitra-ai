# Module map

| Path | Responsibility |
| --- | --- |
| backend/guard.py | Pilot controls, request policy and response headers |
| backend/services/planner.py | Savings calculations, sample account, CSV and deletion |
| frontend/home.html | Product page and pricing |
| backend/main.py | FastAPI, static mounts, transcription, expense parsing and budget endpoints |
| backend/database/journal.py | SQLite state, session handling and journal routes |
| backend/services/coach.py | Spending questions, translation and audio |
| backend/services/receipts.py | Document AI client and receipt validation |
| frontend/index.html | App shell |
| frontend/css | Theme and responsive dashboard |
| frontend/js | Capture, journal, analytics, navigation, coaching and receipt interactions |
| demo/run.py | Temporary sample account with 426 fictional entries |
| tests | Automated module and regression tests |
| docs | Screenshots, checks and dated build notes |

Run from the repository root. Use `python -m uvicorn backend.main:app --reload` or the existing `python -m uvicorn main:app --reload`. Launch sample mode with `python -m demo.run` or `python demo.py`. Test with `python -m unittest discover -s tests -v`. The /web URL prefix maps to frontend. Secrets and private_data stay at the repository root.

## 4.0 investor preview

| Module | Role |
| --- | --- |
| backend/services/portfolio.py | Account-scoped financial records and validation |
| demo/portfolio.py | Fictional accounts, incomes, goals, subscriptions, debts and limits |
| demo/sample.py | Relative-date expense fixtures |
| frontend/js/investor.js | Portfolio dashboard, trends and record editing |
| frontend/js/onboarding.js | First-use states and pay-cycle setup |
| frontend/js/expense-draft.js | Review and confirmation of a conversational expense |
| frontend/js/frame.js | Sidebar, appearance and navigation |
| tests/test_investor.py | Isolation, edits, limits and forecast checks |
| tests/test_modules4.py | Browser script order and fixture boundaries |

Start-Demo.cmd starts showcase.py for isolated evaluation. Start-PaisaMitra.cmd starts the regular local service. The local .env, private_data and venv stay outside release manifests.
