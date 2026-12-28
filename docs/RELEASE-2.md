# PaisaMitra 2.0 · Local evaluation

Developer — **Dattu Naik Mudavath**, Senior Data Scientist

Use fictional records in a local environment. The [roadmap](ROADMAP.md) describes future scope. This release covers a subset.

## Five-minute walkthrough

1. Launch the app and open the trip challenge in a private browser window. This creates a separate demo account. Manual comparison needs no API key.
2. Start with ₹5,000. Inspect the chart and Calendar. A pending ₹1,000 reimbursement contributes zero. The model deducts bills and extra daily essentials before adding confirmed credits each day. It protects the buffer and all active goals immediately.
3. Try ₹3,000 and review the proposal. Approval stores a comparison and an optional reminder. It never books or pays. Each comparison stands alone. Multiple approvals do not reserve funds together.
4. Add Electricity for ₹600 under Calendar today. The ceiling becomes ₹2,400. Activity flags the old plan. Compare again and cancel obsolete alternatives.
5. Select Reports. Review weekly changes, possible duplicate or repeat expenses, or print a month using the browser PDF option. CSV accepts up to 200 rows. Try this in a sample account.

```csv
date,label,amount,category
2026-01-01,Sample tea,35.50,Other
2026-01-01,Sample tea,35.50,Other
```

Only one row should be inserted. Undo immediately before making other changes. Date, case-insensitive label and amount define a duplicate. Identical legitimate purchases require separate entry. Rules apply to future blank-category imports.

6. To test Household, register two fictional personal accounts in separate browser profiles. Create a space and issue a viewer or editor code. The newest code works once for one hour. Share it privately. Members see member names and shared posts. Leaving keeps prior shared contributions. Deleting the space removes the shared board. Personal journal entries stay separate.

## Calculation and operational boundaries

- The assistant uses rules for numeric prices and simple weekday follow-ups in English, Telugu and Hindi. Verify the selected date and number before approval. Voice requires Sarvam access. The separate Voice Coach retains the existing language options. Live speech and translation quality require native-speaker checks.
- Opening funds represent current available cash after existing journal expenses. Subsequent journal changes, including historical imports or corrections, affect the projection. Reconfirm funds after backdating. Enter only extra essentials beyond journal spending. Avoid duplicating costs across journal, daily allowance and schedule. Record paid replaces one upcoming one-time bill with a journal entry today. Reconcile recurring charges manually and reconfirm funds after adjusting schedules. Refresh opening funds at payday.
- The ten-minute proposal expires on journal revision or date change. Only the latest preview can be approved. The activity list is limited to 100 recent changes. Reminders appear on opening or refreshing the app. No background messages.
- Use the PowerShell environment setting `$env:PM_DISABLE_LIVE="1"` before startup to disable transcription, extraction, receipts and the coach, including local coach replies. Manual planning remains available. Keep .env, journal files and backups private.
- Single-process FastAPI and SQLite. Planner requests use /api/v1/forecast, /actions, /preview-import and /circle under the same API prefix. The journal remains the source for recorded expenses. No unattended money movement or bank access.

## Outstanding release work

| Area | Still required |
| --- | --- |
| Planning | Goal ordering and editing, recurring payment reconciliation, quiet hours, background delivery and broader language evaluation |
| Journal | Receipt-to-entry matching, reversible bulk edits, custom CSV mapping, offline conflict handling and accessibility audit |
| Household and pilot | Per-person settlement splits, tenant controls, consent history, support audit and privacy-reviewed aggregate reporting |
| Commercial | Hosted subscriptions, verified billing events, invoices, entitlements, partner credentials, SSO and regional hosting |
| Operations | PostgreSQL migrations, durable jobs, restore drills, load testing, security review, monitoring and independent Windows and Docker validation |

The pricing screen is illustrative. Keep the service local until the relevant checks are complete.

## Upgrade and rollback

Stop the server first. The updater checks file hashes, requires a clean Git checkout, and saves changed originals plus a SQLite backup when the standard database exists under private_data. The backup is under the sibling PaisaMitra-Archive/Before-V2-* folder. A failed test run restores copied source files. No commit or push runs. Review git status and git diff before accepting changes.

For manual recovery, stop the app, preserve any newer data separately and open a clean copy of your prior Git commit. Restore your original .env and the backup journal.sqlite3 into the clean private_data folder. Recreate the virtual environment and run the prior tests. Restoring that snapshot omits any later entries.
