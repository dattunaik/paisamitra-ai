# PaisaMitra AI 2.0

**A voice-first spending planner for Indian households**

> “Can we book our trip this weekend, pay rent on Monday and still have enough until payday?”

PaisaMitra already helps someone check a purchase against today’s budget. The next release should answer the harder question above, show the dates and figures behind the answer, and turn the chosen option into a plan the household can follow.

**Product roadmap · Proposed scope · 28 December 2026**  
Developer — **Dattu Naik Mudavath**, Senior Data Scientist  
[Current repository](https://github.com/dattunaik/paisamitra-ai) · [Existing dashboard](https://github.com/dattunaik/paisamitra-ai/blob/6fc1147/docs/Overview-Desktop.png) · [Current pilot guide](https://github.com/dattunaik/paisamitra-ai/blob/6fc1147/docs/PILOT.md)

[Client demo](#the-client-demo) · [Agent design](#how-the-agent-works) · [Feature roadmap](#feature-roadmap) · [Product design](#product-design) · [Architecture](#architecture) · [Release criteria](#release-criteria) · [Commercial offer](#commercial-offer)

## The client demo

**A trip, a rent payment and ten days until payday.** All figures below are fictional. This is the proposed 2.0 experience.

A customer asks in Telugu, “ఈ వారాంతంలో ట్రిప్‌కి ₹5,000 ఖర్చు చేస్తే, అద్దె చెల్లించడానికి డబ్బు సరిపోతుందా?” They want to know if a ₹5,000 trip leaves enough for rent. The assistant checks the dates, asks whether a pending reimbursement has actually arrived and excludes it when the customer says no.

| What the planner checks | Amount | Basis |
| --- | ---: | --- |
| Opening funds | ₹18,000 | Entered by the customer today |
| Rent due Monday | −₹9,000 | Confirmed bill |
| Essentials through payday | −₹4,000 | Ten days at ₹400, excluding rent |
| Protected emergency buffer | −₹2,000 | Customer preference |
| **Available for the trip** | **₹3,000** | Before any reimbursement |

**Proposed answer** — “You can pay rent after a ₹5,000 booking, but that would use your entire ₹2,000 emergency buffer by payday. A ₹3,000 trip keeps the buffer intact. Want to compare a smaller trip with waiting until payday?”

| Option | Projected funds before payday | Effect on buffer |
| --- | ---: | --- |
| Book for ₹5,000 | ₹0 | ₹2,000 short |
| Cap the trip at ₹3,000 | ₹2,000 | Fully protected |
| Wait until payday | ₹5,000 | ₹3,000 above the buffer |

**The moment to show a buyer:** drag the price from ₹5,000 to ₹3,000. The calendar highlights the lowest projected balance and the warning clears. Approve the ₹3,000 cap and a Friday reminder. The activity log records both changes. No booking, payment or transfer occurs.

Then add a ₹600 electricity bill. The proposed trip ceiling falls to ₹2,400. The assistant explains exactly what changed and requests a new decision. It never silently rewrites the approved plan.

## What exists today

The Day 4 build is a local product preview. The following capabilities are already in the project. Everything in the roadmap below is proposed.

| Area | Current implementation | Change in 2.0 |
| --- | --- | --- |
| Capture | Voice, text, manual rows and receipt drafts | Reconcile repeat purchases, imports and refunds |
| Dashboard | Daily limit, seven-day charts and category totals | Dated cash-flow forecast with a visible low point |
| Planning | One saved goal and a purchase preview | Multiple competing goals, bills and protected funds |
| Voice Coach | Quick topics, question routing and optional playback | Follow-up questions, source-linked explanations and reviewed actions |
| Data | Account-specific SQLite journal, CSV export and backups | Shared workspaces, PostgreSQL, recovery drills and access history |
| Demo | 120 fictional purchases over 30 days | Resettable story with a guided client walkthrough |
| Commercial | Illustrated Plus price, no checkout | Entitlements, subscriptions, onboarding and support |

The current app offers ten Indian languages plus English. Navigation is in English. The Day 4 suite passed 83 tests locally. Live speech quality across all languages, deployment and commercial readiness remain separate checks.

## How the agent works

Start with one coordinator and narrowly scoped tools. The language model interprets requests and explains results. Application code owns the ledger, calculations, permissions and execution.

1. **Understand.** Turn an utterance into a structured request with amount, date, currency, workspace and purpose. Ask one focused question when an answer depends on a missing fact.
2. **Read.** Retrieve only records the signed-in user may see. Identify when balances were last confirmed and which bills are estimates.
3. **Calculate.** Build a dated ledger through the chosen horizon. Count each bill once. Exclude unconfirmed income by default. Compute the minimum projected balance after every event.
4. **Compare.** Return up to three alternatives. Show what each changes, which constraints it satisfies and which assumptions matter.
5. **Request approval.** Show the exact changes, reminder audience, expiry and any data that would leave the app. Let the user edit, reject or approve.
6. **Apply once.** Recheck identity, permissions, expiry and ledger revision on the server. A changed bill invalidates the old proposal. A repeated click returns the original result.
7. **Follow up.** Recalculate on a confirmed change. Send only opted-in alerts. Keep an action receipt with a supported undo or cancellation path.

| Tool | Allowed without a new approval | Requires explicit approval |
| --- | --- | --- |
| Spending analyst | Summarise authorised records and flag unusual entries | Edit or categorise saved rows |
| Receipt assistant | Review an explicitly uploaded receipt and propose matches | Merge or save a draft |
| Goal planner | Compare scenarios and suggest allocations | Save a cap, goal or allocation |
| Reminder service | Show upcoming dates | Schedule, change or share a reminder |
| Household assistant | Explain shared totals within the member's permissions | Invite a member or change visibility |

**Boundaries.** No bank credentials, autonomous transfers, investments, purchases, borrowing or credit decisions. Receipt text and imported notes are untrusted data. They cannot authorise tools. A failed provider request must leave confirmed records intact. Saved preferences are opt-in, visible, editable and removable.

## Feature roadmap

### R1 — Plan through payday

The first release should complete the client demo with manual inputs and fictional data before adding live financial connections.

| Feature | User outcome | Acceptance check |
| --- | --- | --- |
| Payday onboarding | Enter opening funds, next payday, essentials and a buffer | Missing funds prompt a question instead of an invented balance |
| Income and refunds | Track salary, irregular income, refunds and reimbursements | Pending income stays separate from confirmed funds |
| Bills calendar | Schedule rent, subscriptions, EMIs and one-off bills | A paid bill replaces its forecast entry exactly once |
| Purchase comparison | Change price or date and compare alternatives | The trip fixture produces ₹3,000, then ₹2,400 after the new bill |
| Multiple goals | Rank goals, pause one or change a deadline | The same rupee cannot fund two goals |
| Agent inbox | Review proposed changes together with their reasons | Reject, expire, replay and stale-version paths have tests |
| Budget alerts | Receive a daily summary or a warning on a material change | Quiet hours, snooze, dismissal and duplicate suppression work |
| Voice follow-ups | Ask “What if I wait until Friday?” | The prior amount carries over only inside the active conversation |
| Explanation drawer | Inspect dates, inputs, calculation and excluded items | Each number resolves to an authorised source or labelled assumption |

### R2 — Make the journal easier to maintain

- **Import centre.** Preview CSV mappings, validate dates and INR values, flag duplicate rows and undo an import batch.
- **Receipt reconciliation.** Compare date, merchant and amount with recent entries. Show uncertain matches side by side. Retain original images only by explicit choice.
- **Recurring spend.** Suggest recurring payments from history. Confirm cadence, renewal amount and exceptions before adding a bill.
- **Merchant rules.** Let customers teach a category rule, preview affected entries and reverse a bulk edit.
- **Weekly review.** Explain the biggest changes in rupees, show low-data warnings and offer one editable action.
- **Reports.** Export filtered CSV and accessible monthly PDF summaries with a clear date range and calculation definitions.
- **Low-connectivity mode.** Offer opt-in local drafts on trusted devices, visible sync state, conflict review and clear-on-sign-out controls.
- **Accessible voice.** Add transcript correction, currency read-back, speed controls, replay and text equivalents for every voice action.

### R3 — Households and client pilots

- **Shared spaces.** Separate personal and household ledgers. Invite members with expiring links and owner, editor or viewer roles. Default to private entries.
- **Shared goals.** Track contributions and split expenses without exposing private history. Settlement reminders never move funds.
- **Client administration.** Give each organisation isolated settings, branding, usage limits and support contacts. Deny access to individual spending by default.
- **Privacy centre.** Offer session review, device sign-out, data export, consent history and account deletion with explicit backup-retention information.
- **Client reporting.** Provide aggregate adoption and reliability metrics. Suppress small groups and exclude raw financial records and transcripts.
- **Support tools.** Generate a redacted case ID, capture troubleshooting consent and audit temporary support access.

### R4 — Commercial operations

- Hosted checkout, verified payment events, entitlement checks, invoice history, cancellation, failed-payment handling and transparent usage caps.
- Workspace-level service limits, per-feature cost reporting, provider budget alerts and a switch to disable paid features without disabling manual budgeting.
- Versioned partner APIs, scoped credentials, signed notifications and an integration sandbox with fictional records.
- Optional SSO, client themes and regional deployment choices after a buyer validates the requirement.
- Assess regulated data partnerships separately. Bank synchronisation and automatic payments remain outside the initial product scope.

## Product design

Keep **deep teal `#013230`**, **cream `#F3EBDD`** and **orange `#FF6A1F`**. Use DM Serif Display for editorial headlines and Manrope for controls. Test contrast for every text and background pairing. Pair warning colours with words and symbols.

| Surface | Proposed experience |
| --- | --- |
| Homepage | Lead with the trip question. Let visitors adjust the price and see a fictional result before signing up. Keep pricing, privacy and the resettable demo one click away. |
| First sign-in | Choose a language, personal or shared space, then try fictional data or start empty. Ask for microphone access only when recording begins. |
| Overview | Put available funds, next bill and the lowest projected balance above the fold. Give the chart and assistant equal visual weight. |
| Calendar | Show day-by-day running balances. Select a low point to inspect the transactions that caused it. |
| Planning | Keep scenarios side by side on desktop. Use a compact comparison table on mobile. Make the approved plan visually distinct from drafts. |
| Assistant | Provide push-to-talk, editable transcription, suggested follow-ups, source links and a single review button. |
| Activity | Show who approved each change, the affected records, timestamp, delivery status and available recovery action. |
| Mobile | Use five destinations, a reachable capture action and a full-screen review sheet. Preserve drafts when switching views. |

**Design acceptance.** Test at 320, 360, 390, 768, 1024 and 1440 px, plus 200% zoom. Verify keyboard navigation, visible focus, screen-reader labels, reduced motion, chart tables, long Indian-language strings and large INR values. Include empty, loading, offline, denied microphone, expired session and provider error states.

## Architecture

Keep FastAPI and the current frontend through the first release. Separate domains inside the application and measure bottlenecks before splitting services.

```mermaid
flowchart TD
  UI[Web and mobile browser] --> API[FastAPI and access checks]
  API --> Agent[Conversation coordinator]
  Agent --> Read[Authorised queries]
  Read --> Ledger[(PostgreSQL)]
  Agent --> Calc[Cash-flow calculator]
  Agent --> Draft[Proposal store]
  Draft --> Review[User review]
  Review --> Commit[Permission and revision check]
  Commit --> Ledger
  Commit --> Outbox[Event outbox]
  Outbox --> Worker[Reminder worker]
  Agent --> Gateway[Sarvam gateway]
```

### Proposed service contracts

| Endpoint | Behaviour |
| --- | --- |
| `GET /api/v1/forecast` | Return dated balances, assumptions, excluded income and data revision |
| `POST /api/v1/scenarios` | Compare prices and dates without writing journal entries |
| `POST /api/v1/assistant/turns` | Return a clarification, sourced answer or bounded proposal |
| `POST /api/v1/proposals/{id}/approve` | Check owner, permitted tools, payload digest, expiry, revision and idempotency key |
| `POST /api/v1/proposals/{id}/reject` | Close an open proposal without applying it |
| `GET /api/v1/activity` | Return a paginated, permission-filtered action history |

Store currency in integer paise. Use local calendar dates for due dates and UTC timestamps for events. For each date, apply debits before uncertain credits. For a purchase on a given day, take the smallest projected surplus above the protected floor from that purchase through the horizon and floor the result at zero. Surface any earlier deficit separately. Never count reserves both as scheduled payments and protected funds.

### Reliability and scale

| Constraint today | Proposed change | How to prove it |
| --- | --- | --- |
| SQLite and full-history reads | PostgreSQL, workspace-scoped indexes, cursor pagination and daily aggregates | Compare every owner’s row counts and paise totals before cutover |
| Single-process limits | Shared rate limits and per-account provider quotas | Concurrent requests cannot exceed a configured allowance |
| Synchronous provider requests | Timeouts, bounded retries, background jobs and manual fallback | Simulate slow responses, failed uploads and provider downtime |
| Reminder delivery | Transactional outbox, deduplication, retry limits and failed-job review | Restart a worker mid-send and inspect delivery state |
| Session and identity | Verified accounts, recovery, revocation and stronger checks for sensitive changes | Test lost-device recovery and access after role removal |
| Growing operations | Structured redacted logs, traces, latency dashboards and alert ownership | Trace a failed request without recording private content |
| Releases | Locked dependencies, migration checks, staging, feature flags and rollback instructions | Rehearse a failed deployment against a disposable copy |

**Migration order.** Back up SQLite, restore into staging, introduce workspace ownership, migrate a copy, reconcile balances, rehearse cutover and rollback, then schedule a short write freeze. Keep the previous database read-only until acceptance. A rollback after new writes must reconcile those writes first.

### Sarvam and language quality

| Existing integration | Planned improvement |
| --- | --- |
| Saaras | Review uncertain amounts, mixed speech and relative dates before extraction |
| Sarvam 105B Conversations | Structured intents, missing-field prompts and constrained tool selection |
| Document AI | Merchant matching, refund detection and ambiguous-total review |
| Mayura / Sarvam Translate | Translate explanatory text while preserving verified currency amounts and dates |
| Bulbul | Currency-aware phrasing, abbreviated terms, replay controls and pronunciation review |

Build a consented or fictional test set for Bengali, Gujarati, Hindi, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, Telugu and English. Include mixed speech, ₹1,25,450.75, “yesterday”, corrections, negations and background noise. Report results by language. Require native-speaker review before promoting a language as verified. Never assume an available language option proves quality.

## Release criteria

These are **proposed targets**, not measured performance or contractual commitments.

| Area | Evidence required before a paid pilot |
| --- | --- |
| Arithmetic | Exact agreement with all approved fixtures, including paise rounding, refunds, overdue bills and month boundaries |
| Agent control | Zero unauthorised writes in approval, stale-data, adversarial-input and replay tests |
| Data isolation | All cross-workspace read, export, invitation and role-revocation tests pass |
| Performance | At 100 concurrent simulated users with 10,000 entries each, p95 dashboard API response under 500 ms and local forecast under 1 second, excluding provider time |
| Resilience | A provider outage leaves manual entry, saved history and local calculations usable |
| Recovery | Restore rehearsal demonstrates at most 15 minutes of lost writes and service recovery within two hours |
| Accessibility | Complete core workflows with keyboard and screen reader, with no unresolved critical barriers |
| Commercial | Sandbox tests cover duplicate payment events, failed renewals, cancellations and correct access expiry |
| Operations | Named support owner, cost alerts, incident runbook, rollback rehearsal and documented retention policy |

Measure the share of first-time users who complete a purchase comparison, how often they correct a draft, how many plans are approved, and how often customers return for a weekly review. Track projected savings separately from user-confirmed savings.

## Commercial offer

**Start with a household budgeting pilot.** The first buyer should be able to try the core experience without installing software or sharing bank credentials. For organisations, demonstrate the product with fictional data and show a separate, aggregate-only administrative view.

| Proposed offer | Audience | Included after implementation |
| --- | --- | --- |
| Personal · ₹0 | Individuals | Manual journal, basic charts, one goal and limited voice usage |
| Plus · ₹99/month | Frequent planners | Payday forecasts, multiple goals, receipt reconciliation and higher voice limits |
| Family · ₹199/month | Households | Up to five members, shared bills and private spaces |
| Partner pilot · Custom quote | Financial wellness programmes | Branded onboarding, isolated workspaces, usage reporting and support |

These prices are hypotheses. Measure the cost of transcription, model calls, translation, speech, receipt processing, storage and support per active household before promising quotas. Validate willingness to pay with pilot interviews. Do not advertise unlimited usage or take payments before billing and support are ready.

## Build order

1. **Prove the trip calculation.** Add the cash-flow engine, synthetic fixtures and a comparison screen. Demonstrate that a new bill changes the answer correctly.
2. **Prove the agent can be trusted.** Connect voice and text, add the review inbox, record approvals and prevent stale or duplicated actions.
3. **Prove the product survives failure.** Test provider outages, delayed jobs, access isolation, backup recovery and responsive layouts.
4. **Prove the buyer experience.** Hand a fresh workspace to a pilot user. Watch them complete onboarding, compare a purchase, approve a plan and cancel a reminder without coaching.
5. **Open paid access only after the release criteria pass.** Publish verified capabilities, usage limits, support terms and known limitations.

**First milestone:** a visitor opens the demo, asks the trip question, changes the price, approves a reminder and sees the assistant revise its proposal when an electricity bill arrives. Every number is traceable. Every change is reversible or clearly labelled before approval.
