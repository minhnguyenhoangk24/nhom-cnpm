deploy 


huhu



# Smart E-Mobility Hub

**HCMUT · Software Engineering · VNU-HCM urban area**

A single-repository Vietnamese web MVP: responsive HTML/CSS/JavaScript frontend + Node.js Vercel Function + Neon PostgreSQL. The visual identity reuses the supplied Submission #2 styles and logo. No separate frontend/backend deployments, framework build, Docker or always-running server. Node 22 required. Only runtime npm dependency: `pg`.

## Try the local demo (no dependencies or database)

```sh
npm run demo
```

Open http://127.0.0.1:3000. Select `student`, `private` or `operator`; all use `demo1234` in this explicitly local in-memory mode. Data reset on restart. **This mode is not used by the Vercel function.** The initial student has an active trip to demonstrate UC07; return it before picking up another reserved vehicle.

## Deploy to Vercel + Neon

1. Extract the ZIP. Upload the contents of `nhom-cnpm-main` to the root of one GitHub repository (including hidden `.env.example` and `.gitignore`).
2. Create a dedicated Neon PostgreSQL database at https://neon.com. Copy its pooled connection string. Do not use an unrelated production database.
3. Locally, copy `.env.example` to `.env`; set `DATABASE_URL`, `AUTH_SECRET` (32+ random characters), `STUDENT_PASSWORD`, `PRIVATE_PASSWORD`, `OPERATOR_PASSWORD` (distinct strong passwords). Generate a secret with `node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"`.
4. Run `npm install`, `npm run db:init`, `npm test`, `npm run build`. Initialization creates tables and seeds data once, without overwriting operational data on subsequent runs. Commit the generated `package-lock.json` if desired. Never commit `.env`.
5. Import the repo at https://vercel.com/new. Framework Preset: **Other**, Root Directory: repository root. Node.js 22.x. `vercel.json` sets build command `npm run build`, static output `public`, and Node function `/api/index`. Add the same five variables under Settings → Environment Variables. Deploy.
6. Open the deployment, sign in as each of the three configured accounts, verify state persists after refresh. Use `npm run test:db` against a disposable Neon branch with `ALLOW_DB_TESTS=1` to test rollback. See `docs/demo-guide.md`.

The backend uses the standard `pg` driver with pooled Neon connection string. It fails closed if missing DB/auth configuration; it does not silently switch to memory. Deploying is not the same as configuring database credentials and initializing the database.

## Development

```sh
npm install
npm run db:init
npm run dev
npm test
npm run build
```

`bash scripts/setup.sh` or `scripts\setup.bat` automates this after you edit `.env`. `npm run demo` works without `npm install`. `npm run build` is a syntax validation command; the frontend is native JS and does not need bundling. No lockfile supplied because the package registry could not be reached in the creation environment. Generate it with `npm install`.

## Version 1.2 — Extended workspaces

The original landing pages, UC01–UC18 workflows, HCMUT logo, Vietnamese labels and visual design are preserved. Eleven supplementary page types are available in the **TIỆN ÍCH MỞ RỘNG** sidebar group. They are not new numbered use cases from the original assignment.

- Students: personal dashboard, personal activity history with CSV export, persistent search preferences, Hub directory, charging slot lookup, notices, support and FAQ.
- Operator: searchable fleet and CSV export, operational KPI report and Hub CSV export, simulation history, Hub directory, charging slot lookup, targeted announcements, support ticket replies/closure and FAQ.
- Slot lookup uses aggregated real state, never other students' private booking records. Choosing a slot prefills the original charging request form; the server still validates availability on submission.
- Announcements, tickets and preferences are persisted through the existing database transaction adapter and role restrictions. No external email/push notifications, physical IoT or payment integration is claimed.

**Upgrade an existing Neon database:** run `npm install` and `npm run db:init` with the existing database URL before deploying the updated code. The initializer adds the three missing tables without reseeding existing data. Existing historical records lacking timestamps remain intact and display `—`. All extension mutations use the existing global version/audit mechanism (so they can also make earlier simulation snapshots stale).

**Version 1.2 validation:** 43/43 Node tests passed (33 original and 10 extension tests); build syntax check passed; extended Chromium smoke tests passed in offline-render HTTP-bridge mode, including CSV download and mobile navigation. Direct Chromium navigation was blocked by the environment (`ERR_BLOCKED_BY_ADMINISTRATOR`). Live Neon and Vercel deployment were not tested. See `docs/extensions.md` and `docs/extension-test-results.txt`.

## Architecture

- `public/`: original visual design with 17 original distinct page types and 11 supplemental page types.
- `api/index.js`: single Vercel Node function; same-origin JSON endpoints distinguished by `action`.
- `src/http.mjs`: input transport, signed HttpOnly session cookie, role/ownership checks.
- `src/domain.mjs`: service classes, state transitions, resource validation, simulations.
- `src/extensions.mjs`: role-checked support tickets, announcements and preferences.
- `src/repository.mjs`: PostgreSQL transaction adapter and explicitly local test adapter.
- `db/schema.sql`: inspectable schema (initializer in repository).
- `tests/`: runnable Node tests; optional Neon test.
- `docs/`: traceability, demonstration, AI declaration, limitations.

## Scope and validation

Designed to cover UC01–UC18 at MVP level. Parking is capacity-based, not individually numbered physical docks. Charging uses fixed one-hour slots; sessions are separately started/finished by simulated ACK. The simulation is a deterministic illustrative rule model, not calibrated traffic forecasting. Three configured demonstration accounts rather than full university SSO/account registration. Database tables use entity-level JSONB records and indexes (not fully normalized SQL); the service layer enforces relationships and state invariants. All access must use the API; direct database writes are unsupported. A global transaction row lock is a simple correctness-first approach suitable for a small demo, not large-scale production. Polling every four seconds while visible is near-real-time intent, not measured NFR compliance. Full report and UML must be synchronized to reflect concrete implementation choices.

**Validation performed (revision 1.1):** 33 Node tests passed, including a real local HTTP server and the memory transaction adapter. Syntax/build validation passed. Chromium UI workflows passed using `python tests/browser_smoke.py --offline-render`, which renders the actual HTML/CSS/JS and connects its fetch calls to the actual local Node API through a test bridge. Direct browser navigation was blocked by the execution environment. This is not proof of real browser cookie/network behavior or Neon/Vercel deployment. Registry access was unavailable in the original environment; the pg dependency is not bundled and no package lock is supplied. Live Neon tests require your connection string. The 20% low-battery cutoff, fixed charging slots, demo accounts and aggregate parking are MVP design decisions. See `docs/report-alignment.md` for exact screen/method mapping and remaining differences.

Optional browser test (Python Playwright and Chromium installed): `python tests/browser_smoke.py` starts a fresh local demo server automatically. Use `--offline-render` only for the test harness; it does not change deployed code.

Academic disclosure: see `docs/AI_USAGE.md`; review and extend it to accurately describe each member's contributions. The assignment requires a final single PDF including previous reports, real demonstration screenshots and AI usage declaration; this code ZIP is not that PDF.

## Version 1.3 — UI refinement and additional operations

Seven supplemental page types (EXT12–EXT18) extend the original UC01–UC18 without changing their numbering:
- Students: saved Hubs (persistent bookmarks), personal seven-day charging calendar, one rating per completed trip or charging request.
- Operators: maintenance work orders linked to open incidents, equipment health overview, searchable audit log with CSV, service rating analysis and CSV.
- All roles: persistent read/unread announcements, header notification shortcut, accent-insensitive sidebar search (`Ctrl+K` / `Cmd+K`), mobile overlay with Escape-to-close, improved dashboard shortcuts, cards and focus indicators.

The visual refresh preserves the HCMUT branding, Vietnamese labels, existing sidebar and header, and blue/white palette. Work orders do not automatically recover equipment; use the original incident recovery workflow. The calendar shows charging schedules, not arbitrary trip times. All devices and operational data remain simulated.

**Upgrade existing Neon installations:** run `npm install`, then `npm run db:init` against your configured database before deployment. Initialization adds four JSONB tables (`bookmarks`, `noticeReads`, `ratings`, `workOrders`) without deleting existing data. Existing environment variables and Vercel configuration remain unchanged. Run `npm test` and `npm run build` before deployment.

**Validation:** 51/51 automated Node tests and syntax checks passed; extended Chromium smoke tests passed using the local Node API over the existing HTTP test bridge, including new workflows and previous regression scenarios. Live Neon/Vercel deployment and direct browser HTTP navigation were not validated in this environment. See `docs/v1.3.md`.
