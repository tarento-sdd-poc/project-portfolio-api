---
contract-version: 3
skill: write-spec
skill-version: 3.0.0-rc.7
profile: github
kind: initiative
repo: tarento-sdd-poc/project-portfolio-api
role: tech-lead
lane: spec
model: claude-sonnet-5-5
---

# Spec — project-portfolio (project-portfolio-api)

Written for the tech lead and the engineers who build and test this repo. It covers the 13 requirements the grounding put in this repo; REQ-03, REQ-04, REQ-10 and REQ-16 are rendered by `project-portfolio-web` (PRD decision PDC-25) and appear here only as the error, timeout and empty results this API must supply (SDC-04).

Terms. **Cleared** for a project means pre-sales, delivery leadership, or a member of that project, per the synced directory copy. A **complete record** has industry, domain, tech stack, period (start; end or ongoing), status, client name, full summary and anonymised summary. A **maintainer** is delivery leadership (any record) or a member of the record's project key (that record).

## behaviour

- **BEH-01 (REQ-01).** `GET /api/v1/search` accepts text `q` and filters `industry`, `domain`, `stack`, `status`, `period_from`, `period_to`. It lists matching complete records with industry, domain, stack, period, status and anonymised summary; `client_name` and `full_summary` are included only on rows the viewer is cleared for. No match returns an empty list (the web repo renders the empty-result state). Draft records are excluded unless the viewer may edit them (BEH-05).
- **BEH-02 (REQ-02).** Text `q` is matched against the anonymised columns for every viewer, and against `client_name` and `full_summary` only for rows the viewer is cleared for. A row whose only match is in a hidden field is not returned. Search text is never stored or logged: the API's access log drops the query string of `/api/v1/search`, and no log line or error body carries `q` (PDC-14).
- **BEH-03 (REQ-05).** `GET /api/v1/projects/{key}` returns a `FullRecord` (anonymised fields plus `client_name` and `full_summary`) to a cleared viewer.
- **BEH-04 (REQ-06).** The same endpoint returns an `AnonymisedRecord` to anyone else, including a viewer with a shared direct link. The keys `client_name` and `full_summary` are absent from the response body, not null. No error path (404, 409, 503, 504) echoes a hidden field.
- **BEH-05 (REQ-07).** `PUT /api/v1/projects/{key}` creates or edits a record for a maintainer. A record missing any required field is saved as a draft (`status_state: draft`, flagged `incomplete`), returned only to people who may edit it, and left out of search and the coverage count. A viewer who is not a maintainer of that record gets 403 `forbidden` on `PUT`; the read endpoint exposes an `editable` flag so the web repo can omit the edit action. Maintainer status is decided from the directory copy like the tier and is withheld with it while the copy is stale (BEH-08): then `PUT` returns 403 `forbidden` (no hidden field is returned), `meta.editable` is false and no draft is returned. A draft is not found (404 `not_found`) for anyone who may not edit it at that moment, so its existence is not revealed.
- **BEH-06 (REQ-08).** If the saved `anonymised_summary` contains the record's `client_name` (case-insensitive), the save returns 422 `validation` with `fields: ["anonymised_summary"]` and nothing is stored. Input text is stored as given and the API returns it as JSON; escaping on display is the web repo's duty, and the API never builds markup from it.
- **BEH-07 (REQ-09).** The request carries `version` (0 to create) and a client-supplied `request_id`. A matching `request_id` already stored returns the first result with no new row. Otherwise a `version` older than the stored one returns 409 `record_changed`; a matching `version` saves and increments it.
- **BEH-08 (REQ-11).** `python -m portfolio.sync` refreshes the directory copy and records `last_success_at`. Tier is decided per request from the copy: a viewer's role and membership change take effect at the next successful sync. If `last_success_at` is older than 24 h (or never recorded), nobody is given the cleared tier or maintainer rights (BEH-05), a viewer the copy marks as cleared gets `meta.notice: full_details_unavailable`, and `GET /api/v1/admin/sync-status` reports `stale: true`. The alert to app administrators is an ERROR log line `sync.stale`, written by any request that finds the copy stale (at most once per `STALE_ALERT_INTERVAL_S`, default 900 s, per process) and by `python -m portfolio.sync` whenever a run fails while the copy is stale (older than 24 h, or never synced), so it fires without anyone calling the status endpoint; the deployment's log alerting rule on `sync.stale` is the operator's (README).
- **BEH-09 (REQ-12).** A viewer with no entry in the copy, no role, no membership, or an unknown role name (dropped on read) gets the anonymised tier. When the directory source cannot be read, the sync fails closed: the copy is unchanged, and BEH-08's staleness rule applies once it ages out. A would-be cleared viewer in that state gets the same `meta.notice` as BEH-08.
- **BEH-10 (REQ-13).** Every `/api/v1` endpoint except the health probe requires a valid bearer token verified by `IdentityVerifier`. No token, a bad signature or an expired token returns 401 `unauthenticated` and no project content; the web repo redirects to sign-in.
- **BEH-11 (REQ-14).** `GET /api/v1/admin/adoption-report`, for the product owner and app administrators (403 otherwise), returns coverage as complete records whose project key appears in the latest reference list, divided by the list's rows, with the list's `as_of` and all earlier `as_of` dates; when no list is loaded it returns `coverage: "unknown"` and no percentage.
- **BEH-12 (REQ-15).** Each search and each record open writes one usage event: role, event type (`search` or `open`), filter names and values applied, project key (for `open`), `tier` (`full` or `anonymised`, the tier of what was served; for an `open` it is the tier of the record returned, for a `search` it is `full` when any returned row is a `FullRecord`, else `anonymised`; only `open` events feed the report; SDC-08), time; no user id and no `q`. `role` is the viewer's first role in the order `pre_sales`, `delivery_leadership`, `product_owner`, `app_admin`, else `none`. A filter value is stored only when it equals a value held on a stored record (the repository's `known_filter_values()` result, passed to the recorder by the endpoint) or is a period bound; any other value still searches (an empty list) and is stored as `other` (SDC-09). A failed write never fails the request: it is counted in `usage_write_failure` for that week and logged. The report returns, for the last 13 ISO weeks (Monday start, UTC) or a `weeks` query value, `presales_full_open: true|false` (true only when the week holds an event with `role: pre_sales`, `event_type: open` and `tier: full`; zero shown as `false`, counted once per week) and `complete: false` for any week with a write failure.
- **BEH-13 (REQ-17).** `POST /api/v1/admin/reference-list` (delivery leadership and app administrators; 403 otherwise) validates the whole CSV. If every row is valid the list is replaced and a history row (`as_of`, loaded time) is appended. If any row has no project key, an unknown status, a project key that appears twice, or the file carries any column other than `project_key,status` (a name column among them), or the file is not UTF-8 CSV, nothing is saved, the previous list stays in force and the response is 422 listing each bad row by project key (by row number when the key is missing) with its reason. A reload replaces, never appends.

## interfaces

**CTR-01 — company directory (consumer).** Operation: read each employee's identity, roles (`pre_sales`, `delivery_leadership`, `product_owner`, `app_admin`) and project keys. Port: `DirectoryPort.fetch_snapshot() -> list[DirectoryEntry]` where `DirectoryEntry = {identity, roles: set[str], project_keys: set[str]}`. POC adapter: `FileDirectoryAdapter(path)` reads `tests/fixtures/directory.json`-shaped JSON (`{"people":[{"identity","roles":[],"projects":[]}]}`); the adapter is read-only. Errors: unreadable or malformed source raises `DirectorySourceError`, and the sync exits non-zero, leaves the copy and `last_success_at` unchanged. Unknown role names are dropped. Versioning: the port is the seam; a real adapter changes nothing above it. `python -m portfolio.sync` is the only writer of the copy.

**CTR-02 — reference list (consumer).** Operation: `POST /api/v1/admin/reference-list`, `multipart/form-data` with `file` (CSV, UTF-8, at most 1 MiB, at most 5,000 rows) and `as_of` (ISO date). Header exactly `project_key,status`; `status` is `active` or `closed`; keys are unique. Response 200 `{as_of, rows, history_as_of: [...]}`. Errors: 422 `{code: "validation", fields: [{"key"|"row", "reason"}]}` (a duplicate key is listed under its key with reason `duplicate project_key`; a body that is not UTF-8 CSV or has a wrong header is one entry `{"row": 1, "reason": ...}`), 403 for other roles, 413 `too_large` over 1 MiB or 5,000 rows. Versioning: the exact header is the format version; a different header is rejected, and a later format ships as a new header or a new path, never silently accepted.

**HTTP surface (SDC-04, not a CTR).** Consumed by `project-portfolio-web` (PDC-25). Base `/api/v1`: `GET /search`, `GET /projects/{key}`, `PUT /projects/{key}`, `POST /admin/reference-list`, `GET /admin/adoption-report`, `GET /admin/sync-status`, `GET /health` (no token). Error body `{code, message, retryable, fields?}`: 401 `unauthenticated`, 403 `forbidden`, 404 `not_found`, 409 `record_changed`, 413 `too_large`, 422 `validation`, 503 `unavailable` (store down; `retryable: true`), 504 `timeout` (over 10 s; `retryable: true`). A record is `AnonymisedRecord` `{project_key, industry, domain, tech_stack (list of strings), period_start, period_end (null = ongoing), status (active|closed), anonymised_summary}`, or `FullRecord`, which adds `client_name`, `full_summary`, `status_state` (`draft`|`complete`) and `version` (the value the next `PUT` sends). `GET /search` returns `{results: [AnonymisedRecord | FullRecord], meta}` with no paging (the PRD sizes the catalogue at about 2,000 records); `period_from` and `period_to` are ISO dates and match records whose period overlaps the range. `GET /projects/{key}` returns `{record, meta}`. `PUT /projects/{key}` takes a JSON body `{version, request_id, industry, domain, tech_stack, period_start, period_end, status, client_name, full_summary, anonymised_summary}` and returns 200 `{record: FullRecord, meta: {editable: true, incomplete: bool}}` for a create and for an edit, the record carrying its new `version`. `GET /admin/adoption-report` returns `{coverage: number|"unknown" (percent, one decimal), as_of: date|null, earlier_as_of: [date], weeks: [{week: "YYYY-Www", presales_full_open: bool, complete: bool}]}`. `GET /admin/sync-status` returns `{last_success_at: ISO UTC|null, age_hours: number|null, stale: bool}`. Read responses carry `meta.notice` (null or `full_details_unavailable`) and, for a record, `meta.editable`. No new interface changes an existing one: nothing is built yet.

## data

All tables are new (migration `0001_initial`); PostgreSQL in production, in-memory SQLite in tests.

| Table | Fields | Owner / lifetime |
|---|---|---|
| `project` | `project_key` (unique), `industry`, `domain`, `tech_stack`, `period_start`, `period_end` (null = ongoing), `status`, `client_name`, `full_summary`, `anonymised_summary`, `is_complete`, `version`, `updated_at`. `client_name` and `full_summary` are hidden fields (ADR 0002). | Maintainers; kept while the app is in service |
| `save_receipt` | `request_id` (unique), `project_key`, `resulting_version`, `created_at` | Idempotent saves; purged with usage events (400 days) |
| `directory_person` / `directory_membership` | identity, roles; (identity, project_key) | The sync; copy only, replaced each sync, a person absent from the snapshot is deleted (removed within 24 h of leaving, OPQ-02) |
| `sync_state` | `last_success_at`, `last_attempt_at`, `last_error` | The sync |
| `usage_event` | `week` (ISO), `role`, `event_type`, `tier`, `filters` (JSON; values only from stored record values or `other`), `project_key`, `at`; no user id, no search text | Usage recorder; 400 days (OPQ-02), purged by `python -m portfolio.purge` |
| `usage_write_failure` | `week`, `count` | Usage recorder; same retention, purged by `python -m portfolio.purge` |
| `reference_list` / `reference_list_row` | list: `as_of`, `loaded_at`, `is_current`; rows: `project_key`, `status` (no names) | Delivery leadership; until replaced, history of `as_of` dates kept |

The directory copy is removed within 24 h of an employee leaving only while the sync runs at least that often; the README documents an hourly schedule, and when the sync stops the staleness rule withholds the cleared tier and the `sync.stale` alert fires (BEH-08), while the stale copy itself stays until a sync succeeds (accepted risk, bounded by the alert). Project keys in the usage log and the reference list are assumed to carry no client name (ASM-06); if that proves false, an alias column replaces the key (PDC-16), which this spec does not build. The PRD's "removed within 24 h of leaving the directory" (OPQ-02) is therefore met only while the sync succeeds; the PM should confirm that the fail-closed tier plus the alert is an acceptable bound when it does not. Migrations are forward-only Alembic revisions, so a release can be rolled back without losing records or the usage log. The backfill is new entry; no data is migrated.

## decisions

- **SDC-01 (interface, CTR-01, tdd-only, Q1).** Directory port with a single `FileDirectoryAdapter` over a seeded fixture; `python -m portfolio.sync` run by hand or a trivial scheduler, records `last_success_at`; staleness checked per request against 24 h; missing entry or stale copy gives the anonymised tier; `/admin/sync-status` kept; the `sync.stale` alert is written by requests and by a failed sync run, not only by the endpoint (BEH-08). Maintainer rights are withheld with the cleared tier while the copy is stale (BEH-05, BEH-08). A real directory adapter is a later initiative behind the same port. Resolves GRI-06 (sync and sync-age tracking).
- **SDC-02 (interface, CTR-02, tdd-only, Q2).** CSV upload with an `as_of` date, header exactly `project_key,status`, all-or-nothing replace with history, 422 listing rows.
- **SDC-03 (data-model, tdd-only, Q3).** SQLAlchemy 2 and Alembic; PostgreSQL in production, in-memory SQLite in tests; portable lowercase `LIKE`; integer `version` and unique `request_id`; retention by `python -m portfolio.purge` (usage events, `usage_write_failure` and `save_receipt` rows older than 400 days). Resolves GRI-06 (store). Q8: stays `tdd-only` because records are reached only through the repository and Alembic migrations, so a later initiative adds a field or swaps the engine without a change above them.
- **SDC-04 (interface, untrusted input and personal data, tdd-only, Q4).** `/api/v1` REST, `IdentityVerifier` with HMAC tokens in the POC, one error body, 10 s timeout returning 504; 413 for an over-size upload. Tokens are `base64url(payload).base64url(HMAC-SHA256(payload, AUTH_TOKEN_KEY))` with payload `{sub, exp}` where `sub` is the directory identity; `python -m portfolio.auth mint <identity>` issues one for the POC, and the seeded identities are those of `tests/fixtures/directory.json`. Resolves GRI-04 (error and timeout contract for the web repo). Q8: stays `tdd-only` because `IdentityVerifier` is the seam and OIDC replaces the HMAC adapter without a change above it.
- **SDC-05 (adr, adr-required, Q5).** Tier enforced in one viewer-aware repository over a single table; see [ADR 0002](../../specification/adr/adr-0002-tier-enforcement-in-repository.md), which supersedes ADR 0001 (Q7). Resolves GRI-06 (field filtering and tier decision).
- **SDC-06 (test-policy, tdd-only).** `python -m pytest` with `testpaths = tests/acceptance, tests/unit`; `tests/verify` for the live PostgreSQL check, run with `DATABASE_URL` set to a PostgreSQL database; without it the check is skipped and does not count as a proof. Resolves GRI-03 (no test command; acceptance not collected). Rationale: no outside service is needed to run the suite.
- **SDC-07 (wave-split, tdd-only).** Four waves, see waves below.
- **SDC-08 (data-model, tdd-only, Q6).** `usage_event` carries `tier` (`full` or `anonymised`), set from what was actually served (an open: the record's tier; a search: `full` when any row is a `FullRecord`); `presales_full_open` counts only `pre_sales` opens with `tier: full`, so an anonymised open during a stale sync does not count as a full one (REQ-15). Not an ADR: local to one table and easily reversed.
- **SDC-09 (data-model, tdd-only, Q9).** A filter value is stored in the usage log only when it equals a value held on a stored record or is a period bound; any other value still searches and returns the empty list (REQ-03 stays the web repo's state) and is stored as `other`. Search text `q` is never stored (PDC-14).

Grounding item GRI-05 (catalog status of both repos to `live`) is an auto-fix on meta, not an engineering decision here; it is done before the spec gate.

## acceptance-tests

Each test is written by `/write-tests` under `tests/acceptance/core/`.

- **ACT-01 (REQ-01, live).** Given a pre-sales viewer and complete records in banking/payments and healthcare, when they search "banking" with domain "payments", then only the matching record is listed with its anonymised fields and the client name and full summary of the record they are cleared for.
- **ACT-02 (REQ-02, unit).** Given a record whose client name "Acme Bank" appears nowhere else, when an uncleared employee searches "Acme Bank", then the result is empty; when a pre-sales viewer searches it, the record is returned.
- **ACT-03 (REQ-05, live).** Given a member of project `PRJ-1042`, when they open it, then the body contains `client_name` and `full_summary`.
- **ACT-04 (REQ-06, unit).** Given an uncleared viewer, when they open `PRJ-1042` directly, then the response body has no `client_name` or `full_summary` key, and the same holds for a 404 or 503 body.
- **ACT-05 (REQ-07, unit).** Given a project member editing their own project and an unrelated employee, when each calls `PUT`, then the member's save works (a missing field leaves a draft only maintainers see) and the employee gets 403.
- **ACT-06 (REQ-08, unit).** Given client name "Acme Bank", when a maintainer saves an anonymised summary "Built for ACME bank", then 422 names `anonymised_summary` and no row changes.
- **ACT-07 (REQ-09, unit).** Given two maintainers at version 3, when the second saves after the first, then 409 `record_changed`; when the same `request_id` is sent twice, then one row and the first result.
- **ACT-08 (REQ-11, live).** Given an engineer added to `PRJ-1042` in the fixture and a sync run, when they open it, then they see the full record; after they are removed from the fixture and the sync runs, only the anonymised record.
- **ACT-09 (REQ-12, unit).** Given a viewer absent from the directory copy, or an unknown role, when they search, then they get the anonymised tier; a would-be cleared viewer with a missing source gets `meta.notice`.
- **ACT-10 (REQ-13, unit).** Given no token, a bad signature and an expired token, when each calls `GET /search`, then 401 `unauthenticated` and no project content.
- **ACT-11 (REQ-14, live).** Given the product owner, a loaded list of 10 rows and 4 matching complete records, when they open the report, then coverage is 40% with the as-of date and earlier dates; with no list it is "unknown"; an employee gets 403.
- **ACT-12 (REQ-15, unit).** Given a search with filters (one a value no record holds) and a record open, when the events are read, then role, event type, tier, filters and project key are stored with no user id and no `q`, and the unknown filter value is stored as `other`; a week without a pre-sales open reads `false`; a failed write leaves the response successful and marks the week `complete: false`.
- **ACT-13 (REQ-17, unit).** Given a CSV with a row with no key, one with status "paused", and a `project_name` column, when delivery leadership uploads it, then 422 lists the rows and the previous list stays; a valid file replaces the list and adds its as-of date; a non-loader gets 403.
- **ACT-14 (REQ-07, unit).** Given a draft record, when a non-maintainer searches or opens it, then it is not listed, the open returns 404 `not_found`, and it does not count toward coverage.
- **ACT-15 (REQ-11, unit).** Given `last_success_at` 25 h ago, when a pre-sales viewer searches for a hidden field, then they get anonymised results and `meta.notice`, `/admin/sync-status` reports `stale: true`, and an ERROR line `sync.stale` is logged by the search itself; a sync run that fails with no `last_success_at` recorded also logs it.
- **ACT-17 (REQ-15, unit).** Given a pre-sales viewer who opens `PRJ-1042` in week 5 while the sync is 25 h old and again in week 6 after a sync, when the product owner reads the series, then week 5 shows `presales_full_open: false` and week 6 shows `true`.
- **ACT-18 (REQ-11, unit).** Given a member of `PRJ-1042` who left the project in the directory but is still listed in a copy synced 25 h ago, and a draft of `PRJ-1042`, when they `PUT` the record, open it and open the draft, then `PUT` is 403 `forbidden` with no hidden field in the body, the read has no `client_name` or `full_summary` key and `meta.editable` false, and the draft is 404.
- **ACT-19 (REQ-15, unit).** Given a log capture and a search with text "Acme Bank", when it completes, then no log record (access, error or usage) contains "Acme Bank".
- **ACT-16 (REQ-15, unit).** Given usage events, `usage_write_failure` rows and `save_receipt` rows 401 days old, when `python -m portfolio.purge` runs, then they are deleted and 399-day-old ones remain.

## waves

**Wave 1 — foundation (TSK-W1-01 to 03).** The project setup with the single test command that collects acceptance and unit tests (SDC-06), the store and migration (SDC-03), and the error body, timeout and sign-in layer (SDC-04). Proves the repo builds, migrates and refuses unsigned requests before any feature exists.

**Wave 2 — directory, tiers, usage (TSK-W2-01 to 03).** The sync, the staleness rule and viewer resolution (SDC-01), and the usage recorder with its purge. Tier resolution comes before the repository because the repository takes a `Viewer`. Proves REQ-11 and REQ-12 and the data rules of REQ-15.

**Wave 3 — records and read paths (TSK-W3-01 to 03).** The viewer-aware repository (SDC-05, ADR 0002), maintenance (validation, concurrency, idempotency), then the search and read endpoints with usage events. Proves REQ-01, REQ-02, REQ-05 to REQ-09 and that hidden fields never reach or match an uncleared viewer.

**Wave 4 — reference list, report, run guide (TSK-W4-01 to 03).** The CTR-02 loader, the adoption report that reads the list and usage events, and the README plus the live PostgreSQL check. Proves REQ-14, REQ-17, and on PostgreSQL the search (REQ-01), a member's record read (REQ-05), a sync with a tier change (REQ-11) and the adoption report (REQ-14), which are the requirements the PRD marks `live`.

## manifest

```json
{
  "prd": "project-portfolio",
  "grounding": "docs/grounding/project-portfolio/report.md",
  "round": 3,
  "read": [
    "docs/grounding/project-portfolio/report.md",
    "docs/grounding/project-portfolio/prd.md",
    "docs/grounding/project-portfolio/questions.md",
    ".harness/profile.yaml",
    "AGENTS.md",
    "README.md",
    "docs/spec/project-portfolio/questions.md",
    "docs/spec/project-portfolio/review.md",
    "docs/specification/adr/adr-0001-tier-enforcement-in-repository.md"
  ],
  "behaviour": [
    {
      "id": "BEH-01",
      "req": "REQ-01"
    },
    {
      "id": "BEH-02",
      "req": "REQ-02"
    },
    {
      "id": "BEH-03",
      "req": "REQ-05"
    },
    {
      "id": "BEH-04",
      "req": "REQ-06"
    },
    {
      "id": "BEH-05",
      "req": "REQ-07"
    },
    {
      "id": "BEH-06",
      "req": "REQ-08"
    },
    {
      "id": "BEH-07",
      "req": "REQ-09"
    },
    {
      "id": "BEH-08",
      "req": "REQ-11"
    },
    {
      "id": "BEH-09",
      "req": "REQ-12"
    },
    {
      "id": "BEH-10",
      "req": "REQ-13"
    },
    {
      "id": "BEH-11",
      "req": "REQ-14"
    },
    {
      "id": "BEH-12",
      "req": "REQ-15"
    },
    {
      "id": "BEH-13",
      "req": "REQ-17"
    }
  ],
  "acceptance": [
    {
      "id": "ACT-01",
      "req": "REQ-01",
      "proof": "live"
    },
    {
      "id": "ACT-02",
      "req": "REQ-02",
      "proof": "unit"
    },
    {
      "id": "ACT-03",
      "req": "REQ-05",
      "proof": "live"
    },
    {
      "id": "ACT-04",
      "req": "REQ-06",
      "proof": "unit"
    },
    {
      "id": "ACT-05",
      "req": "REQ-07",
      "proof": "unit"
    },
    {
      "id": "ACT-06",
      "req": "REQ-08",
      "proof": "unit"
    },
    {
      "id": "ACT-07",
      "req": "REQ-09",
      "proof": "unit"
    },
    {
      "id": "ACT-08",
      "req": "REQ-11",
      "proof": "live"
    },
    {
      "id": "ACT-09",
      "req": "REQ-12",
      "proof": "unit"
    },
    {
      "id": "ACT-10",
      "req": "REQ-13",
      "proof": "unit"
    },
    {
      "id": "ACT-11",
      "req": "REQ-14",
      "proof": "live"
    },
    {
      "id": "ACT-12",
      "req": "REQ-15",
      "proof": "unit"
    },
    {
      "id": "ACT-13",
      "req": "REQ-17",
      "proof": "unit"
    },
    {
      "id": "ACT-14",
      "req": "REQ-07",
      "proof": "unit"
    },
    {
      "id": "ACT-15",
      "req": "REQ-11",
      "proof": "unit"
    },
    {
      "id": "ACT-16",
      "req": "REQ-15",
      "proof": "unit"
    },
    {
      "id": "ACT-17",
      "req": "REQ-15",
      "proof": "unit"
    },
    {
      "id": "ACT-18",
      "req": "REQ-11",
      "proof": "unit"
    },
    {
      "id": "ACT-19",
      "req": "REQ-15",
      "proof": "unit"
    }
  ],
  "interfaces": [
    {
      "ctr": "CTR-01",
      "role": "consumer",
      "operation": "Read each employee's identity, roles and project memberships through DirectoryPort (FileDirectoryAdapter in the POC)"
    },
    {
      "ctr": "CTR-02",
      "role": "consumer",
      "operation": "Load or replace the reference list through POST /api/v1/admin/reference-list"
    }
  ],
  "decisions": [
    {
      "id": "SDC-01",
      "kind": "interface",
      "disposition": "tdd-only",
      "refs": [
        "CTR-01",
        "REQ-11",
        "REQ-12"
      ],
      "resolves": [
        "GRI-06"
      ],
      "decision": "Read the directory through a DirectoryPort. The POC ships one FileDirectoryAdapter that reads a seeded JSON fixture of identity, roles and project memberships. python -m portfolio.sync (run by hand or a trivial scheduler) replaces the stored copy in one transaction and records last_success_at. The API compares last_success_at with now on every request (24 h limit, REQ-11). A missing copy entry or a stale copy gives the anonymised tier (REQ-12). GET /api/v1/admin/sync-status is kept; the sync.stale alert is written by requests and by a failed sync run, not only by the endpoint (BEH-08). Maintainer rights are withheld with the cleared tier while the copy is stale (BEH-05, BEH-08). A real directory adapter is a later initiative behind the same port.",
      "rationale": "One writer to the copy, and a staleness check that works even if the job dies; the ADR test fails because the port keeps the schedule easy to change later.",
      "q": "Q1"
    },
    {
      "id": "SDC-02",
      "kind": "interface",
      "disposition": "tdd-only",
      "refs": [
        "CTR-02",
        "REQ-17"
      ],
      "decision": "POST /api/v1/admin/reference-list takes a CSV file and an as_of date. The header must be exactly project_key,status; status is active or closed; any other column rejects the whole load. Validation runs fully before one transaction replaces the list and appends a history row. Failure returns 422 listing rows by project key, or by row number when the key is missing.",
      "rationale": "Matches the PMO export delivery leadership has, and a strict header makes the no-name-column rule checkable in one place; a later initiative can change the format.",
      "q": "Q2"
    },
    {
      "id": "SDC-03",
      "kind": "data-model",
      "disposition": "tdd-only",
      "refs": [
        "REQ-09",
        "REQ-11",
        "REQ-15",
        "REQ-17"
      ],
      "resolves": [
        "GRI-06"
      ],
      "decision": "SQLAlchemy 2 with Alembic migrations. PostgreSQL in production; in-memory SQLite for unit and acceptance tests with portable lowercase LIKE search. Records carry an integer version for optimistic concurrency and each save a unique request_id for idempotency. Retention runs through python -m portfolio.purge (usage events, usage_write_failure and save_receipt rows, 400 days, OPQ-02); the directory copy for a person absent from the latest snapshot is deleted by the sync. Q8: stays tdd-only because records are reached only through the repository and Alembic migrations, so a later initiative adds a field or swaps the engine without a change above them.",
      "rationale": "Fast self-contained tests with a production-grade store, and request_id plus version give REQ-09 without locks; the repository layer lets a later initiative swap the store.",
      "q": "Q3"
    },
    {
      "id": "SDC-04",
      "kind": "interface",
      "disposition": "tdd-only",
      "refs": [
        "REQ-13",
        "REQ-04",
        "REQ-10",
        "REQ-16",
        "REQ-06"
      ],
      "resolves": [
        "GRI-04"
      ],
      "decision": "Versioned /api/v1 REST surface with a bearer token checked by a replaceable IdentityVerifier (POC: HMAC-signed tokens from a seeded file; OIDC is a later initiative). One error body {code, message, retryable, fields?} with 401, 403, 404, 409, 422, 503, and a 10 s server timeout returning 504 {code: timeout, retryable: true}, never a partial list or record; 413 for an over-size upload. Tokens are base64url(payload).base64url(HMAC-SHA256(payload, AUTH_TOKEN_KEY)) with payload {sub, exp}, sub being the directory identity; python -m portfolio.auth mint <identity> issues one for the POC. Responses are built per viewer. Q8: stays tdd-only because IdentityVerifier is the seam and OIDC replaces the HMAC adapter without a change above it.",
      "rationale": "Keeps REQ-13 and the web repo's error and timeout states testable now and mirrors the directory port approach.",
      "q": "Q4"
    },
    {
      "id": "SDC-05",
      "kind": "adr",
      "disposition": "adr-required",
      "refs": [
        "REQ-02",
        "REQ-06"
      ],
      "resolves": [
        "GRI-06"
      ],
      "decision": "Enforce the visibility tier in one viewer-aware repository over a single records table: an uncleared viewer's queries never select, match or return client_name or full_summary; responses use separate AnonymisedRecord and FullRecord types, and only the repository builds a FullRecord. Supersedes ADR 0001 (Q7).",
      "adr": "docs/specification/adr/adr-0002-tier-enforcement-in-repository.md",
      "q": "Q5"
    },
    {
      "id": "SDC-06",
      "kind": "test-policy",
      "disposition": "tdd-only",
      "refs": [
        "REQ-01"
      ],
      "resolves": [
        "GRI-03"
      ],
      "decision": "The test command is python -m pytest. pyproject.toml sets testpaths to tests/acceptance and tests/unit, so one command collects both; tests/verify holds the live PostgreSQL check and runs when DATABASE_URL points at PostgreSQL. Unit and acceptance tests use in-memory SQLite, a stub clock and the FileDirectoryAdapter over tests/fixtures/directory.json.",
      "rationale": "One command collects acceptance and unit tests, which the grounding found missing; no external service is needed to run them."
    },
    {
      "id": "SDC-07",
      "kind": "wave-split",
      "disposition": "tdd-only",
      "refs": [
        "REQ-01"
      ],
      "decision": "Four waves: 1 foundation (setup, store, error and sign-in layer); 2 directory, tiers and usage recorder; 3 records, search and read endpoints; 4 reference list, adoption report, run guide. Tier resolution comes before the repository because the repository takes a Viewer.",
      "rationale": "Each wave ends with a proof that does not need the next; the tier guard exists before any record can be read."
    },
    {
      "id": "SDC-08",
      "kind": "data-model",
      "disposition": "tdd-only",
      "refs": [
        "REQ-15",
        "REQ-11",
        "REQ-12"
      ],
      "decision": "usage_event carries tier (full or anonymised), set from what was actually served (an open: the record tier; a search: full when any row is a FullRecord); presales_full_open counts only pre_sales opens with tier full, so an anonymised open during a stale sync does not count as a full one.",
      "rationale": "Local to one table and easily reversed, so the ADR test fails; it keeps the PRD's search and open event types.",
      "q": "Q6"
    },
    {
      "id": "SDC-09",
      "kind": "data-model",
      "disposition": "tdd-only",
      "refs": [
        "REQ-15",
        "REQ-01"
      ],
      "decision": "A filter value is stored in the usage log only when it equals a value held on a stored record or is a period bound; any other value still searches and returns the empty list and is stored as other. Search text q is never stored.",
      "rationale": "Keeps free text, which can carry a client name, out of a log read by people outside the cleared tier (PDC-14), without adding an error state the PRD does not describe.",
      "q": "Q9"
    }
  ],
  "traces": [
    {
      "req": "REQ-01",
      "behaviour": [
        "BEH-01"
      ],
      "tasks": [
        "TSK-W1-01",
        "TSK-W3-01",
        "TSK-W3-03",
        "TSK-W4-03"
      ],
      "acceptance": [
        "ACT-01"
      ]
    },
    {
      "req": "REQ-02",
      "behaviour": [
        "BEH-02"
      ],
      "tasks": [
        "TSK-W3-01",
        "TSK-W3-03"
      ],
      "acceptance": [
        "ACT-02"
      ]
    },
    {
      "req": "REQ-05",
      "behaviour": [
        "BEH-03"
      ],
      "tasks": [
        "TSK-W3-01",
        "TSK-W3-03",
        "TSK-W4-03"
      ],
      "acceptance": [
        "ACT-03"
      ]
    },
    {
      "req": "REQ-06",
      "behaviour": [
        "BEH-04"
      ],
      "tasks": [
        "TSK-W3-01",
        "TSK-W3-03"
      ],
      "acceptance": [
        "ACT-04"
      ]
    },
    {
      "req": "REQ-07",
      "behaviour": [
        "BEH-05"
      ],
      "tasks": [
        "TSK-W1-02",
        "TSK-W3-01",
        "TSK-W3-02"
      ],
      "acceptance": [
        "ACT-05",
        "ACT-14"
      ]
    },
    {
      "req": "REQ-08",
      "behaviour": [
        "BEH-06"
      ],
      "tasks": [
        "TSK-W3-02"
      ],
      "acceptance": [
        "ACT-06"
      ]
    },
    {
      "req": "REQ-09",
      "behaviour": [
        "BEH-07"
      ],
      "tasks": [
        "TSK-W1-02",
        "TSK-W3-02"
      ],
      "acceptance": [
        "ACT-07"
      ]
    },
    {
      "req": "REQ-11",
      "behaviour": [
        "BEH-08"
      ],
      "tasks": [
        "TSK-W1-02",
        "TSK-W2-01",
        "TSK-W2-02",
        "TSK-W4-03"
      ],
      "acceptance": [
        "ACT-08",
        "ACT-15",
        "ACT-18"
      ]
    },
    {
      "req": "REQ-12",
      "behaviour": [
        "BEH-09"
      ],
      "tasks": [
        "TSK-W2-01",
        "TSK-W2-02"
      ],
      "acceptance": [
        "ACT-09"
      ]
    },
    {
      "req": "REQ-13",
      "behaviour": [
        "BEH-10"
      ],
      "tasks": [
        "TSK-W1-03",
        "TSK-W2-02"
      ],
      "acceptance": [
        "ACT-10"
      ]
    },
    {
      "req": "REQ-14",
      "behaviour": [
        "BEH-11"
      ],
      "tasks": [
        "TSK-W4-02",
        "TSK-W4-03"
      ],
      "acceptance": [
        "ACT-11"
      ]
    },
    {
      "req": "REQ-15",
      "behaviour": [
        "BEH-12"
      ],
      "tasks": [
        "TSK-W1-02",
        "TSK-W2-03",
        "TSK-W3-03",
        "TSK-W4-02",
        "TSK-W3-01"
      ],
      "acceptance": [
        "ACT-12",
        "ACT-16",
        "ACT-17",
        "ACT-19"
      ]
    },
    {
      "req": "REQ-17",
      "behaviour": [
        "BEH-13"
      ],
      "tasks": [
        "TSK-W1-02",
        "TSK-W4-01"
      ],
      "acceptance": [
        "ACT-13"
      ]
    }
  ],
  "handoff": {
    "stage": "write-spec",
    "outcome": "pass",
    "next": "write-tests"
  }
}
```
