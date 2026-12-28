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
| demo/run.py | Temporary sample account with 120 fictional entries |
| tests | Automated module and regression tests |
| docs | Screenshots, checks and dated build notes |

Run from the repository root. Use `python -m uvicorn backend.main:app --reload` or the existing `python -m uvicorn main:app --reload`. Launch sample mode with `python -m demo.run` or `python demo.py`. Test with `python -m unittest discover -s tests -v`. The /web URL prefix maps to frontend. Secrets and private_data stay at the repository root.
