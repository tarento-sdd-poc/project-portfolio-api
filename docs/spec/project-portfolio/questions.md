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

# Questions — project-portfolio

## Q1 of 5 — How does the API read the directory and keep its copy fresh? (contract CTR-01)

- question: Which way does this service pull roles and project memberships from the company directory (contract CTR-01), and what runs the sync that requirement REQ-11 (tier changes within 24 h, fail closed after 24 h) depends on?
- scenario: CTR-01 says the app only reads the directory, never writes it, and keeps a server-side copy of identity, roles and project keys. Requirement REQ-12 says that when the directory is down or has no entry for a viewer, the viewer gets the anonymised tier. Requirement REQ-11 says that if the last successful sync is older than 24 h, no one sees the cleared tier and app administrators are alerted. Grounding items GRI-06 (sync schedule and sync-age tracking undecided) and GRI-03 (no build setup) leave the sync runner open. The directory's actual protocol is unconfirmed (assumption ASM-03 was accepted unconfirmed), so the spec has to define a port that any directory adapter fits behind.
- example: An engineer is added to project key "PRJ-1042" in the directory at 10:05. The 11:00 sync copies the change. At 11:02 she opens the record and sees the client name (journey JRN-05). If every sync fails from Monday 09:00 and the last success was Sunday 08:00, from Monday 08:00 onward every viewer gets the anonymised tier, a would-be cleared viewer sees "full details temporarily unavailable", and `/admin/sync-status` reports the age.
- recommendation: A — Disposition `tdd-only`. A gives one writer to the copy and a staleness check that still works if the job dies; the red-team rival that skips the stored copy (decision PDC-19) is off the table either way. On the ADR test it fails the "outlives this initiative" part, because the port keeps the schedule easy to change later, so no ADR file is needed.
- options:
  - A: A `DirectoryPort` interface plus one adapter. A scheduled job, run by an external scheduler as `python -m portfolio.sync`, pulls the full snapshot hourly and replaces the stored copy in one transaction. It stores `last_success_at`. Every API request compares that time with now. Failures and staleness over 24 h are logged and raised on an admin-only `/admin/sync-status` endpoint.. Pros: One run per schedule however many API replicas exist. The staleness check does not depend on the job being alive. Leavers are removed because the snapshot replaces the copy.. Cons: Needs a scheduler outside the API process. Hourly polling is a number we pick, not one the PRD gives..
  - B: The same port, but the sync runs inside the API process on an in-process scheduler (APScheduler).. Pros: No extra infrastructure to deploy.. Cons: Every replica runs its own sync. A stuck worker fails silently until the 24 h check trips. Harder to test..
  - C: No scheduler. The first request after the copy turns older than 1 h triggers a pull before it answers.. Pros: Smallest moving parts.. Cons: A directory outage lands on user requests and eats the 2 s search budget of requirement REQ-04 (searching state, failure at 10 s). The first viewer after a quiet night pays for the sync..
- raiser: tech-lead
- blocks: false
- kind: interface
- answer: A, adapted for the POC. DirectoryPort interface with a single FileDirectoryAdapter that reads a seeded JSON/CSV fixture of roles and project memberships (no real directory exists; ASM-03 stays unconfirmed and is out of scope for this POC). Sync runs as python -m portfolio.sync, invoked manually or by a trivial scheduler, and records last_success_at. Staleness is checked per request against the 24 h limit (REQ-11); directory missing or no entry gives the anonymised tier (REQ-12). Keep /admin/sync-status. Disposition tdd-only, no ADR. A real directory adapter is a later initiative behind the same port.
- round: 1
- applies-to: 1

## Q2 of 5 — How does delivery leadership load the reference list? (contract CTR-02)

- question: What format and endpoint does the API use to load or replace the reference list of client projects (contract CTR-02), so that requirement REQ-17 holds: a fully valid list replaces the old one, any invalid row refuses the whole load, and invalid rows are listed back?
- scenario: CTR-02 says delivery leadership exports the list from PMO or finance records, and it carries only project key, status and an as-of date, never a project or client name. Requirement REQ-17 says a row with no project key, an unknown status, or a name column makes the whole load fail; nothing is saved, the previous list stays, and the problems come back by project key (by row number when the key is missing). Only delivery leadership and app administrators may load it; everyone else gets no action and direct calls are refused. Requirement REQ-14 (the adoption report) reads the newest list and shows its as-of date plus earlier as-of dates. The PRD declares untrusted input for these rows (decision PDC-10), and no format exists yet, so `/write-spec` cannot guess the format and how strict the check is.
- example: Delivery leadership uploads a 212-row CSV with `as_of=2026-12-01`. Row 57 has an empty project key and row 140 has status "paused". The API answers 422 with `[{"row":57,"reason":"missing project_key"},{"key":"PRJ-2210","reason":"unknown status 'paused'"}]`. The earlier list stays in force and the adoption report still shows its as-of date. A corrected upload replaces the list, and the report shows 2026-12-01 together with the earlier as-of dates.
- recommendation: A — Disposition `tdd-only`. A is the format delivery leadership already has, and the strict header makes the "no name column" invariant checkable in one place. On the ADR test it passes the viable-options and run-time parts, but fails "outlives this initiative" and "one adr concern", since a later initiative can change the format without breaking others, so no ADR file is needed.
- options:
  - A: `POST /admin/reference-list` takes a CSV file plus an `as_of` date. The header must be exactly `project_key,status`; any other column (such as `project_name` or `client_name`) rejects the whole load. Status is `active` or `closed`. Everything is validated before one transaction replaces the list and appends a history row. Failure returns 422 with `[{key_or_row, reason}]`.. Pros: Matches how a PMO export arrives. A strict header check means a name column can never slip through.. Cons: The API has to parse CSV safely: size cap, encoding, duplicate keys. The `as_of` date is typed by the loader, not read from the file..
  - B: The same endpoint takes a JSON body `{as_of, rows:[{project_key, status}]}`. Same rules and same 422 shape.. Pros: Typed input, simpler parsing, easy to unit-test. Unknown fields are rejected by the schema.. Cons: Delivery leadership must convert their export to JSON, which is a barrier for non-engineers..
  - C: Both formats are accepted on the same endpoint.. Pros: The most convenient for loaders.. Cons: Two parsers on untrusted input, two sets of tests, and two ways for a name column to sneak in..
- raiser: tech-lead
- blocks: false
- kind: interface
- answer: A — CSV upload with an as_of date; header exactly project_key,status; any other column rejects the whole load; all-or-nothing replace with history; 422 with rows listed back. Disposition tdd-only.
- round: 1
- applies-to: 2

## Q3 of 5 — Which store holds records, the directory copy, the usage log and the reference list? (data-model)

- question: Which database and schema approach does this service use for project records, the synced directory copy, usage events and the reference list, given there is no store, no `pyproject.toml` and no test command yet (grounding items GRI-06 and GRI-03)?
- scenario: The PRD needs several kinds of stored data. Project records have a draft or complete state, the version needed for requirement REQ-09 (a later changed save is refused, a repeated identical save creates no duplicate), and visible and hidden fields; search over about 2,000 records must answer within 2 s at p95. The directory copy holds identity, roles and project keys, and `last_success_at` (requirement REQ-11, tier changes within 24 h). Usage events are kept 400 days with no user id and no search text (requirement REQ-15, retention confirmed in open question OPQ-02). The reference list keeps its history of as-of dates (requirement REQ-17). The PRD also says a release can be rolled back without losing records or the usage log. The data shape is the tech lead's call because it fixes what is stored, for how long, and how it migrates. The earlier answer on the directory adapter (decision SDC-01, a seeded fixture) means tests must run without any outside system.
- example: A maintainer saves record `PRJ-1042` at version 3. A second maintainer, still on version 3, saves a different change; the store sees version 4 already exists and refuses it with "record changed". A double-clicked save that repeats the same `request_id` returns the first result and creates no second row. Usage events older than 400 days are deleted by `python -m portfolio.purge`, and the directory copy for a person absent from the latest snapshot is deleted by the next sync.
- recommendation: A — Disposition `tdd-only`. A keeps unit and acceptance tests fast and self-contained while PostgreSQL stays the production target, and `request_id` plus `version` give REQ-09 without locks. On the ADR test it passes the viable-options and run-time parts, but a later initiative can swap the store behind the repository layer, and the data-authority concern is already fixed by the PRD (the server store is the authority), so no ADR file is needed.
- options:
  - A: SQLAlchemy 2 with Alembic migrations. PostgreSQL in production; SQLite in memory for unit and acceptance tests. Queries stay portable, using lowercase `LIKE` for text search. Records carry an integer `version` for optimistic concurrency, and each save carries a client-supplied `request_id` with a unique constraint, so a repeated identical save is a no-op. Retention is a purge command, `python -m portfolio.purge`.. Pros: Fast tests with no container. One schema, migrations kept across versions (rollback-safe). 2,000 records is far below what `LIKE` handles in 2 s.. Cons: Test dialect differs from production, so a live proof against PostgreSQL is still needed. `LIKE` is not ranked search..
  - B: SQLAlchemy 2 and Alembic on PostgreSQL only, with `tsvector` full-text search. Tests run against a real PostgreSQL through a container.. Pros: Production-like tests. Better text matching.. Cons: Tests need Docker. Full-text search over only the visible columns is more complex to keep correct (requirement REQ-02, a hidden field must never match). Heavier for a POC..
  - C: A single SQLite file in every environment.. Pros: The least setup.. Cons: One writer at a time, awkward for multiple replicas, and no clear rollback and backup story for the 99% availability target..
- raiser: tech-lead
- blocks: false
- kind: data-model
- answer: A — SQLAlchemy 2 + Alembic; PostgreSQL in production, in-memory SQLite for unit and acceptance tests; portable lowercase LIKE search; integer version for optimistic concurrency and a unique request_id for idempotent saves; retention via python -m portfolio.purge. Disposition tdd-only.
- round: 1
- applies-to: 3

## Q4 of 5 — What is the HTTP surface, sign-in check and error contract the web repo relies on? (interface)

- question: How does the API authenticate callers, expose search, records, maintenance, the usage report and the admin endpoints, and report failure and timeouts, so that `project-portfolio-web` can render the states it owns (grounding item GRI-04)?
- scenario: The PRD declares untrusted input and personal data (decision PDC-10), so this interface decision is yours. Requirement REQ-13 (not signed in, no content) says anyone not signed in with the company identity gets no project content. Requirements REQ-04 (searching state, failure at 10 s), REQ-10 (saving state, entered values kept) and REQ-16 (record loading state, no partial record) are visible states that the web repo renders (decision PDC-25 made the web repo own them). The API therefore must return clear error and timeout results. Requirements REQ-06 (hidden fields absent from anything delivered) and REQ-07 (draft visible only to those who may edit it) mean the record JSON itself changes by viewer. The company sign-in system is not specified, and the POC has no identity provider, so the choice is how far to go.
- example: A browser calls `GET /api/v1/projects/PRJ-1042` with no token and gets 401 `{"code":"unauthenticated","retryable":false}`. An intern with a valid token gets 200 whose JSON has no `client_name` and no `full_summary` keys at all (REQ-06). A slow store makes `GET /api/v1/search?q=banking` exceed 10 s, and the caller gets 504 `{"code":"timeout","retryable":true}` and no list, so the web repo shows its failure message with retry (REQ-04).
- recommendation: A — Disposition `tdd-only`. A keeps REQ-13 and the error contract testable now, and it mirrors the port approach already chosen for the directory. On the ADR test it passes the viable-options and run-time parts but not one concern, since the tier-enforcement pattern is asked in Q5 and the sign-in adapter can be replaced later, so no ADR file is needed.
- options:
  - A: A versioned `/api/v1` REST surface. Sign-in is a bearer token validated by a replaceable `IdentityVerifier` interface; the POC adapter checks HMAC-signed tokens issued from a seeded file, and a real OIDC verifier is a later initiative behind it. No valid token returns 401. Endpoints: `GET /search`, `GET /projects/{key}`, `PUT /projects/{key}` (with `version` and `request_id`), `POST /admin/reference-list`, `GET /admin/adoption-report`, `GET /admin/sync-status`. Errors are one JSON body `{code, message, retryable, fields?}`: 401, 403, 404, 409 (record changed), 422 (validation, naming the field), 503 (store or directory down). The server enforces the 10 s limit with a request timeout and returns 504 `timeout`, never a partial list or record.. Pros: Same pattern as the directory port: real identity swaps in later. One stable error shape for the web repo. Every response is built per viewer, so the hidden fields are not in the payload.. Cons: The POC token scheme is not the real company sign-in, so REQ-13 is proven against the interface only. The web repo must wait for this contract before it builds its states..
  - B: The same endpoints, but the API trusts a header (such as `X-User`) set by a gateway in front of it.. Pros: Smallest code.. Cons: Anything that reaches the API directly can claim any identity, which breaks the fail-closed rule in the security nfr..
  - C: The same surface with full OIDC against a real provider from the start.. Pros: Real sign-in on day one.. Cons: No provider exists for the POC, so work and tests stall on infrastructure that is outside this initiative..
- raiser: tech-lead
- blocks: false
- kind: interface
- answer: A — versioned /api/v1 REST; bearer token via a replaceable IdentityVerifier (POC: HMAC-signed tokens from a seeded file, OIDC later); one error body {code,message,retryable,fields?} with 401/403/404/409/422/503 and a 10 s server timeout returning 504; per-viewer responses. Disposition tdd-only.
- round: 1
- applies-to: 4

## Q5 of 5 — Where is the tier enforced, so hidden fields never reach or match an uncleared viewer? (ADR)

- question: Which architectural pattern guarantees requirements REQ-02 (a search never matches a hidden client name or full summary for an uncleared viewer) and REQ-06 (hidden fields are absent from anything delivered), and should it be recorded as an ADR?
- scenario: Client name and full summary are visible only to the cleared tier (decision PDC-03: pre-sales, delivery leadership, and members of that project). Requirement REQ-01 (search lists matching complete records) applies to everyone. Requirement REQ-12 (directory missing means the anonymised tier) and requirement REQ-11 (a sync older than 24 h withholds the cleared tier) both turn the tier off server-side, per request. The later onboarding, induction and commercials initiatives (decision PDC-02, catalogue first) will add more fields to the same record, so the way hidden data is guarded sets the pattern for them. No accepted ADR exists in `docs/specification/adr`. This is an `adr` decision, so it is always the tech lead's call.
- example: An intern searches for "Acme Bank", a client name that appears only in a hidden client name field of `PRJ-1042`. With A, the search query has no clause on `client_name`, so the project is not returned. A pre-sales viewer running the same search gets `PRJ-1042`, and the response is a `FullRecord`. When the directory sync is 25 h old, the repository treats the pre-sales viewer as uncleared, and the same search returns nothing for that project.
- recommendation: A — Disposition `adr-required`, concern `security-model`. It passes every ADR test part: A and B are both viable under the PRD, they differ at run time (hidden columns read or never read), later initiatives need the pattern for new fields, and it is one concern with no earlier ADR to supersede. A is cheaper than B while keeping hidden fields off the query path, and a structural test can check that only the repository touches those columns.
- options:
  - A: One records table. A single repository layer takes a `Viewer` (tier and project memberships) and builds the column list: an uncleared viewer's query never selects, matches or returns `client_name` or `full_summary`. Search text is matched only against the columns that tier may see. The response builders are two separate types (`AnonymisedRecord`, `FullRecord`), and the API cannot serialise a full one for an uncleared viewer.. Pros: One schema and one code path. Hidden columns are never read for an uncleared viewer, so a bug in a view cannot leak them. New fields get a tier when added.. Cons: The guarantee lives in code: every future query must go through the repository, and a review or test must enforce that..
  - B: Two tables: `project_public` and `project_restricted`, joined only for cleared viewers. The uncleared code path has no access to the restricted table.. Pros: The strongest guarantee: a missing restriction cannot expose what the query never joins. Easy to explain in an audit.. Cons: Two tables to keep in step for one record, and a draft or complete state to coordinate across both. Every later field needs a placement decision..
  - C: One table, with the API fetching whole records and stripping hidden fields before sending, and filtering search hits afterwards.. Pros: Simplest queries.. Cons: Hidden fields are read and matched for everyone, so a missed strip or a timing difference leaks a client; REQ-02 depends on every caller remembering to filter..
- raiser: tech-lead
- blocks: false
- kind: adr
- answer: A — one records table; a single Viewer-aware repository builds the column list so uncleared queries never select, match or return client_name or full_summary; separate AnonymisedRecord and FullRecord response types. Disposition adr-required, concern security-model.
- round: 1
- applies-to: 5

## Q6 of 9 — What does a usage `open` event record, so the report can say "full record"?

- question: Should the `open` event record which tier the record was served in, so the weekly measure counts only pre-sales opens that actually delivered a full record (requirement REQ-15)?
- scenario: `/review-spec` found that requirement REQ-15 asks the report to show, per week, "whether a pre-sales user opened a full record", but behaviour BEH-12 stores only role, event type, filters, project key and time. During a stale sync (requirement REQ-11) or a missing directory entry (requirement REQ-12), a pre-sales viewer is served the anonymised record, and that open is indistinguishable from a full one, so the day-90 success measure (decision PDC-06, 10 of 13 weeks) would be overstated. The event table is stored data and the PRD declares personal data, so this is the tech lead's call.
- example: A pre-sales viewer opens `PRJ-1042` in week 5 while the last sync is 25 h old. The viewer is served an `AnonymisedRecord`, and the event is stored as `role: pre_sales, event_type: open, tier: anonymised, project_key: PRJ-1042`. Week 5 reads `presales_full_open: false`. After the next sync, a second open is stored with `tier: full` and week 5 reads `true`.
- recommendation: A — It keeps the PRD's `search` and `open` vocabulary and records one extra fact, the tier served, which holds no identity. It fails the ADR test: it is local to one table and easy to reverse, and there is only one real design.
- options:
  - A: Add a `tier` column (`full` or `anonymised`) to `usage_event`, set from the record actually served. `presales_full_open` is true for a week only if a `pre_sales` event with `tier: full` exists.. Pros: Exact, and the figure is right during stale or missing-directory periods. The value is a tier, not an identity, so nothing personal is added.. Cons: One more stored field than the PRD's event list names. The recorder needs the repository's result, so task TSK-W3-03 passes the served tier in..
  - B: Keep the columns and split the event type: `open_full` when a `FullRecord` was served, `open` when an `AnonymisedRecord` was served.. Pros: No new column; the type carries the meaning.. Cons: The PRD's event types are `search` and `open`. The split changes that vocabulary, and every reader of the log has to know it..
- raiser: tech-lead
- blocks: false
- kind: data-model
- answer: A — Add a tier column (full or anonymised) to usage_event, set from the record actually served; presales_full_open is true for a week only if a pre_sales event with tier full exists. Disposition tdd-only.
- round: 2
- applies-to: 8

## Q7 of 9 — How do we fix the strawman option in ADR 0001?

- question: ADR 0001 is accepted and cannot be edited. How should the decision on where the tier is enforced (decision SDC-05) be re-recorded so that its Considered Options are all real?
- scenario: `/review-spec` scored row S4 critical. Option C in ADR 0001 ("One table, fetch whole records and strip or filter in the API layer") reads and matches hidden fields for every viewer. That breaks decision PDC-11 (search only the fields the viewer can see) and the PRD Security NFR ("never searchable by one"), and the ADR test says an option that breaks the PRD is a strawman, not an option. The chosen outcome (single viewer-aware repository, requirements REQ-02 and REQ-06) is not in question; only the options list is. The only compliant route is a new ADR that supersedes ADR 0001 on the same concern, `security-model`.
- example: ADR 0002, "Enforce the visibility tier in one viewer-aware repository over a single records table (supersedes ADR 0001)": same outcome, `supersedes: adr-0001-tier-enforcement-in-repository`. Considered Options: the repository option and the two-tables option. ADR 0001 stays on disk with its status changed to `superseded` by the tool, never edited by hand.
- recommendation: A — It removes the strawman with the least new design, and both remaining options satisfy the PRD and behave differently at run time. B adds an option the POC cannot test.
- options:
  - A: ADR 0002 supersedes ADR 0001, same decision. Considered Options are the two that satisfy the PRD: one table with the viewer-aware repository, or two tables (`project_public`, `project_restricted`) joined only for cleared viewers. The old option C appears under Context as rejected because it breaks decision PDC-11.. Pros: Smallest change; the ADR test passes on A and B at run time (hidden columns never read, versus never joined).. Cons: Two ADR files cover one decision until the supersede is read; reviewers follow one link..
  - B: ADR 0002 supersedes ADR 0001 and replaces option C with a third viable option: one table, with the database enforcing the tier through two database roles and column grants that the repository switches between.. Pros: A real third alternative with a different run-time guarantee (the database refuses a hidden column).. Cons: The tests run on in-memory SQLite, which has no column grants, so the option can be proven only in the live PostgreSQL check; it adds setup to a POC..
  - C: Leave ADR 0001 as it is and record the point only in the spec.. Pros: No new file.. Cons: The strawman stays in the accepted record, so row S4 fails again and the spec loops without improving..
- raiser: tech-lead
- blocks: false
- kind: adr
- answer: A — ADR 0002 supersedes ADR 0001 with the same decision; Considered Options are the repository option and the two-tables option; the old option C is recorded under Context as rejected because it breaks PDC-11. Disposition adr-required, concern security-model.
- round: 2
- applies-to: 5

## Q8 of 9 — Do the store choice and the token scheme need an ADR?

- question: Should decision SDC-03 (PostgreSQL with SQLAlchemy and Alembic, tested on SQLite) and decision SDC-04 (HMAC tokens behind a replaceable `IdentityVerifier`) stay `tdd-only`, or does either pass the ADR test and need its own record?
- scenario: `/review-spec` row S4 asks whether anything hard to reverse was played down to `tdd-only`. Both decisions reference stored data or personal data, so the tech lead decides the disposition. The later initiatives (decision PDC-02: onboarding, induction, commercials) will add fields to the same store and sit behind the same sign-in, so both choices outlive this initiative. The ADR test also needs two options that satisfy the PRD and differ at run time, one concern each, and no ADR of this initiative on the same concern. ADR 0002 covers `security-model`, so a token-scheme ADR would have to take a different concern, such as `integration-pattern`.
- example: "SDC-03 stays `tdd-only`: records live behind the repository and Alembic migrations, so a later initiative adds a column or swaps the engine without touching callers. SDC-04 stays `tdd-only`: `IdentityVerifier` is the seam, and OIDC replaces the HMAC adapter without a change above it."
- recommendation: A — The two ports make both choices easy to reverse, which fails the "reversing is costly" part of the ADR test; the repository itself is already recorded in ADR 0002. I'd say so in the spec decision text so S4 can see it was weighed.
- options:
  - A: Both stay `tdd-only`. The spec already records each decision and its reason.. Pros: No extra files. The port and the repository layer keep both swappable (the directory port approach, `IdentityVerifier`), so reversing costs little.. Cons: If a later initiative changes the store or the sign-in, it finds the reason only inside this spec..
  - B: SDC-03 becomes `adr-required` (concern `data-authority`); SDC-04 stays `tdd-only`.. Pros: The store is the part a later initiative cannot easily swap once records exist, and the ADR names the viable alternative (a document store).. Cons: A document store would also satisfy the PRD, but the POC never considered it, so the ADR may be written after the fact..
  - C: Both become `adr-required` (SDC-03 `data-authority`, SDC-04 `integration-pattern`).. Pros: Strongest record for both.. Cons: SDC-04 passes only one part of the test: the replaceable verifier makes it cheap to reverse, so the ADR would restate the spec..
- raiser: tech-lead
- blocks: false
- kind: data-model
- answer: A — Both SDC-03 and SDC-04 stay tdd-only; the spec decision text states that the ports make each easy to reverse.
- round: 2
- applies-to: 3

## Q9 of 9 — What may a usage-log filter value contain?

- question: Should the search filters (`industry`, `domain`, `stack`, `status`) accept only known values, so the usage log never stores free text (requirement REQ-15, decision PDC-14)?
- scenario: `/review-spec` row S6 found that behaviour BEH-12 stores "filter names and values applied", and the spec never says the values are limited. If `domain` or `stack` take any string, a pre-sales user could type a client name into a filter. That value would be stored in `usage_event` for 400 days and read by the product owner, who is outside the cleared tier. Decision PDC-14 stopped keeping search text for exactly this reason. The log is stored data with personal-data exposure, so this is the tech lead's call. Filtering against known values is also visible to users (a typed value that matches nothing), so it has to stay inside the PRD.
- example: "Filter values are stored only when they equal a value held on a stored record (industry, domain, stack, status) or are a period bound; any other value is searched as given, returns the empty list, and is logged as `other`. Search text `q` is never stored."
- recommendation: B — It keeps free text out of the log while still returning the empty list the PRD asks for (requirement REQ-03), so no user-visible behaviour changes. A would add an error state the PRD does not describe, which is a product question, and C drops data the PRD says is kept.
- options:
  - A: Filter values are matched against the values that exist on stored records (an unknown value returns 422 `validation` naming the filter, and nothing is logged). The log keeps only values that exist.. Pros: The log can never hold a typed client name unless the value is already a record field.. Cons: A filter value that exists nowhere returns 422 instead of an empty list. Requirement REQ-03 asks for an empty result, so the web repo handles one more state..
  - B: Filter values are stored only if they match a stored value; an unknown value still searches (empty list) and is logged as `other`.. Pros: An unknown filter still returns the empty list, so the empty-result state (requirement REQ-03) is the only one the web repo needs.. Cons: The list of known values is queried on each search, and `other` hides what people tried to filter on..
  - C: Store filter names only and drop the values from the log.. Pros: Simplest; no free text can reach the log.. Cons: The PRD says the event keeps "the filters applied"; dropping the values loses what pre-sales looked for, which the report may use..
- raiser: tech-lead
- blocks: false
- kind: data-model
- answer: B — Filter values are stored only if they match a stored record value or are a period bound; an unknown value still searches (empty list) and is logged as other. Search text q is never stored. Disposition tdd-only.
- round: 2
- applies-to: 9
