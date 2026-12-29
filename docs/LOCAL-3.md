# PaisaMitra 3.0 · Local preview

**Developer** Dattu Naik Mudavath, Senior Data Scientist

This build targets local walkthroughs using fictional data. It extends 2.0 Preview. No live billing, hosted deployment, banking access or automated payments.

## Run a presentation

Use Python 3.11. Run `Start-Demo.cmd` from the extracted directory. It creates or reuses venv, installs packages, runs tests and opens /discover on a free local port. Allow internet for initial package installation. After setup, `venv\Scripts\python.exe showcase.py` skips installation and tests. The exhibition server uses private_data/exhibition.sqlite3 and a separate pm_exhibition cookie. This launcher disables Sarvam routes, test checkout and operator metrics. Browser narration is optional and may depend on your device's speech service.

Each sample is a separate account with 120 seeded transactions over 30 days. Samples expire after one hour and are cleaned up when new samples start. Switch demo signs out. Up to 100 sample slots exist at once. The couple and family examples model a single combined budget. For real multi-login testing, create two fictional personal accounts in separate browser profiles and use Household.

| Profile | Monthly illustration | Example purchase | Initial ceiling |
| --- | ---: | --- | ---: |
| Asha | ₹50,000 | Weekend trip | ₹3,000 |
| Kabir | ₹65,000 | New phone | ₹7,500 |
| Meera & Jay | ₹85,000 | Holiday | ₹6,000 |
| Tara | ₹42,000 | Camera lens | ₹1,600 |
| Arun | ₹12,000 | Concert | ₹980 |
| Nisha | ₹90,000 | Festival | ₹6,500 |

Monthly amounts illustrate profiles. Opening funds drive the actual forecast. The prior 30 days are already reflected in the starting cash. Additional journal expenses reduce headroom.

## A 90-second demonstration

1. Pick Asha. Point out ₹18,000 cash, ₹9,000 scheduled rent, ₹4,000 essentials and ₹2,000 protected. The ₹1,000 pending reimbursement stays excluded. Ask “Why?”.
2. The ₹5,000 trip leaves a ₹2,000 shortfall. Try ₹2,000. Review and confirm. Available room is now ₹1,000. Another ₹2,000 cannot be reserved.
3. Add the ₹600 electricity bill. Room falls to ₹400. Record the trip as spent. Room stays ₹400 because the payment replaces its hold. Never use Record spent if you already logged it. Release the hold instead.
4. Ask “Salary 10 days late”. Inspect daily lows on the time slider. Delay is a temporary 0–30 day extension, with no assumed salary injection.
5. Show the weekly comparison, EMI estimates, occasion templates and salary illustration. Use Dashboard for the existing journal. Calendar & plans opens the earlier planner with reports, imports and household.

## How decisions work

**Compare** leaves money free. **Reserve** protects an amount immediately until release or settlement. It carries across budget refreshes. **Record spent** adds today's confirmed expense and closes the hold in one transaction. The server rechecks amount, revision, date and expiry. Earlier comparison-only approvals are preserved. The decision centre and payday planner share the protected floor. The daily budget remains a separate journal metric.

A bill match needs an active one-time bill and the same owner, date, label and amount in the journal. Review before matching. If there is no exact match, reconcile manually. Monthly and weekly schedules do not auto-reconcile. Historical imports and edits affect journal adjustments. Reconfirm current funds after backdating or at payday. New household posts record member count for per-entry equal-share estimates. Prior posts lack historical splits. No per-person debt collection.

Mitra routes simple typed questions locally. Try “Bills”, “Top category”, “Can I spend 2000?”, “What about tomorrow?” and “Salary 10 days late”. Recent messages live in the page only. Review fields before approving. No autonomous background agent. The guided tour is interactive. The briefing uses browser speech with permission. Calendar & plans has separate voice features in normal mode.

## Updating an existing Git checkout

Stop the server. Extract beside the existing clean 2.0 checkout into PaisaMitra-V3. Check git status and save your own changes first. The updater targets the original 2.0 preview layout. It copies only the upgrade manifest, checks hashes, backs up existing affected files plus the standard journal under the sibling PaisaMitra-Archive/Before-V3-* directory, and runs tests. It does not change .env, Git history or the virtual environment. A failing test restores copied source files. For database rollback stop the server, preserve newer data, restore the backup into a separate clean prior checkout and verify totals. Never commit private_data, backups, credentials or an extracted kit.

```powershell
git status --short
.\venv\Scripts\python.exe ..\PaisaMitra-V3\Update-Project.py
.\Start-Demo.cmd
```

## Normal mode and optional services

Run `Start-PaisaMitra.cmd`. The default URL is http://127.0.0.1:8000. Use the actual printed port. Open /discover in a private window for samples. Sign out and register a personal fictional account for sandbox testing. Preserve existing .env lines, including SARVAM_API_KEY. Add only missing settings and restart.

```dotenv
PAYMENT_MODE=test
RAZORPAY_KEY_ID=
RAZORPAY_KEY_SECRET=
PM_ADMIN_TOKEN=
```

- **/sandbox** accepts only configured rzp_test_ keys and personal accounts in local mode. Plus ₹99 and Family ₹149 are single test orders. The checkout widget loads on demand. The server checks order ownership, signature, captured status, paid order and INR amount before recording success. Use only provider-approved test details. Keep the page open to retry a pending verification. No recurring subscription, paid entitlements, invoice, webhook or refund processing. Mocked tests do not establish live connectivity or gateway compatibility.
- **/operator** shows aggregate counters and feedback in normal local mode. Set a private random token of at least 24 characters, restart and enter it there. Do not reuse payment secrets. No full admin CMS or role manager. Ratings include fictional samples and should never be presented as real adoption.
- **/app** contains Day 4 workflows. Sarvam credentials and network access are optional for live features and may use credits.
- Keep both servers on loopback. The operator view, household and gateway need independent security review before hosting. No public exposure is intended.

## Scope and follow-up

New Bootstrap 5.3.3 assets are bundled in frontend/vendor with the license. Earlier screens retain their original styles. The database remains SQLite. No migration to React or PostgreSQL. Remaining work includes full localization, full statement and screenshot ingestion, persistent conversational memory, scheduled notifications, password recovery and MFA, a full admin and CMS, subscription lifecycle and enterprise controls. Automated tests cover selected cases. Verify on Windows and with test providers before presenting live services.
