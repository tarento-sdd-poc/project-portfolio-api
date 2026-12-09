---
contract-version: 3
skill: write-prd
skill-version: 3.0.0-rc.7
profile: github
kind: initiative
repo: tarento-sdd-poc/tarento-sdd-poc-meta
role: product-manager
lane: pm
model: claude-opus-5-5
supersedes: null
---

# PRD — project-portfolio

## summary

- **Job:** pre-sales finds a past or present client project by industry or domain to use as a reference; any employee sees what the company has delivered and with which stacks.
- **Shape:** catalogue-first (PDC-02): one searchable project record with two visibility tiers (PDC-03). Onboarding, induction and commercials are later initiatives on the same record.
- **Data:** records in the app's server store; roles and project membership synced from the company directory only; usage logged as role, event type, filters, project opened and time — no user id and no search text (PDC-04, PDC-14).
- **Decided in readiness:** record maintainers are delivery leadership (any record) and project members (their own project) — no one outside the cleared tier sees a client name (PDC-12); the coverage reference list carries no client name and no project name, only project key, status and as-of date (PDC-07, PDC-15); the PM accepts building on the untested main claim (PDC-13); the usage log keeps no search text, so no client name reaches the product owner or administrators through it (PDC-14); project keys are assumed to carry no client name, with an app-issued alias as the fallback (ASM-06, PDC-16).
- **Promoted:** after five readiness rounds the PM promoted this shape (PDC-17), accepting one risk at the cap: the app repo was not yet in the service catalogue (PDC-18); grounding has since settled it as two repos (PDC-25). A rival that reads roles live from the directory with no stored copy was named by the red team; the PM skipped drafting it (PDC-19).
- **Adjacent changes:** none — no live PRD exists. **Supersedes:** none.
- **Accepted assumptions:** the PM overrode all five prd-gate assumptions and builds on them unconfirmed, each with its fallback: client contracts allow internal naming (ASM-02, PDC-20), the directory holds roles and membership (ASM-03, PDC-21), a backfill owner exists (ASM-04, kill, no owner named, PDC-22), a reference list exists (ASM-05, PDC-23), project keys carry no client name (ASM-06, PDC-24); the main claim (ASM-01) is tested at release.

## intent

**Today:** knowledge of what the company has delivered lives in people's heads, scattered documents and old proposals. Pre-sales asks around for a reference project in a given industry; employees cannot see what was built, for whom or with which stack; the knowledge decays as teams move on.

**After:** one internal place holds a structured record of every client project, present and past. Pre-sales searches it and opens the full record, client name included. Every other employee sees the same projects without client identity. The record becomes the base that later onboarding, induction and commercial initiatives build on.

## job

**Job:** when someone in the company needs to know *what we have done before*, they find it in one place without asking around.

Jobs in the brief (outline), and which this PRD serves:

| Id | Job | Actor | This PRD |
|---|---|---|---|
| J1 | Find a project by industry or domain as a reference | Pre-sales | Yes |
| J2 | See what projects ran, with their stack, at a basic level | Any employee | Yes |
| J3 | Get up to speed on a newly joined project | New joiner | No — later initiative |
| J4 | Run a joining checklist and induction | HR / Ops | No — later initiative |
| J5 | See a project's commercials with its details | Project manager | No — later initiative |

Shapes considered (outline):

| Shape | Jobs | Verdict | Reason |
|---|---|---|---|
| everything-together | J1–J5 | not chosen | Needs role-tiered access, people data, commercial data and a workflow before any job gets value |
| **catalogue-first** | J1, J2 | **chosen (PDC-02)** | Builds the project record every other job depends on, using the least sensitive data |
| onboarding-first | J3, J4 | not chosen | Drops past projects, the part only this record can serve |
| no-build (tagged SharePoint/Confluence list) | — | not chosen | Cannot restrict client identity per role, so J1 would lose client names |

## why-now

**No trigger.** The brief names no date, deal or event. If nothing ships, the harm is low but compounding: pre-sales keeps asking around for references, and knowledge of closed projects decays as their teams leave. Nothing breaks on a date; this PRD is sequenced on value, not urgency.

## success-measure

**Outcome:** pre-sales repeatedly uses the catalogue to find named reference projects, on a catalogue that record maintainers have filled.

| | (a) Coverage | (b) Pre-sales use |
|---|---|---|
| Counted | Share of client projects active or closed in the last 5 years that have a complete record (entered by record maintainers) | Weeks in which a pre-sales user opens at least one full (named) record |
| Threshold | ≥ 80% | ≥ 10 of 13 weeks |
| Kill | < 50% | < 4 of 13 weeks |
| Window | First 90 days after launch | First 90 days after launch |
| Lands in | Adoption report (REQ-14), read by the product owner inside the app — no contract (`pm-notes`); from the project store and the reference list | Adoption report (REQ-15), read by the product owner inside the app — no contract (`pm-notes`); from the anonymised usage log |

Source: PDC-06. Kill is either condition at day 90.

## actors

| Actor | Can act? | In this PRD |
|---|---|---|
| Pre-sales | Yes — directory role | Search; open full records, client name included |
| Delivery leadership | Yes — directory role | As pre-sales; owns the backfill (ASM-04); loads the reference list (REQ-17) |
| Project member | Yes — directory membership | Sees the full record of their own project |
| Any employee (incl. interns, contractors) | Yes — signed in | Browse and search the anonymised tier |
| Record maintainer | Yes — a duty, not a directory role: delivery leadership for any record, a project member for their own project's record (PDC-12) | Create and edit records; always inside the cleared tier |
| Product owner (the PM) and app administrators | Yes — directory role | See the adoption report (REQ-14); app administrators also load the reference list (REQ-17) |
| IT / directory admin | Indirect | Source of roles and membership (CTR-01) |
| Client | No | Their identity is shown internally only to the cleared tier (PDC-03) |

## capabilities

| CAP | Capability | Journeys |
|---|---|---|
| CAP-01 | Search and browse projects in the anonymised tier | JRN-01, JRN-02 |
| CAP-02 | Show the full record to cleared viewers only | JRN-01, JRN-02, JRN-05 |
| CAP-03 | Create and maintain project records | JRN-03 |
| CAP-04 | Decide each viewer's tier from directory roles and membership | JRN-01, JRN-02, JRN-05 |
| CAP-05 | Report coverage and pre-sales use | JRN-01, JRN-04 |

## requirements

A **complete record** has: industry, domain, tech stack, period (start; end or ongoing), status (active or closed), client name, full summary and anonymised summary. **Cleared** for a project means: pre-sales, delivery leadership, or a member of that project, per CTR-01.

| REQ | CAP | Condition / event | Observable result | Evidence |
|---|---|---|---|---|
| REQ-01 | CAP-01 | A signed-in employee searches by text or filters on industry, domain, tech stack, status or period | Matching complete records are listed with industry, domain, stack, period, status and anonymised summary; the client name and full summary appear only for projects the viewer is cleared for | live |
| REQ-02 | CAP-01 | A viewer not cleared for a project searches for text that appears only in that project's client name or full summary | That project is not returned, so a search never reveals a hidden client | unit |
| REQ-03 | CAP-01 | A search or filter matches nothing | The viewer sees that nothing matched, with the active filters shown and a way to clear them | live |
| REQ-04 | CAP-01 | Results are not ready within 2 s | A visible searching state is shown; at 10 s it becomes a failure message with a retry, and no partial list is shown as if complete | live |
| REQ-05 | CAP-02 | A cleared viewer opens a record | The record shows the client name and full summary in addition to the anonymised fields | live |
| REQ-06 | CAP-02 | A viewer not cleared opens a record, including by a shared direct link | Only the anonymised fields are shown; the client name and full summary are not present in anything delivered to that viewer | unit |
| REQ-07 | CAP-03 | A record maintainer (delivery leadership for any record; a project member for their own project's record) creates or edits a record; anyone else tries to | A maintainer's record saves; until complete it is a draft, shown only to the people who may edit that record and marked incomplete. Everyone else is offered no edit action and direct attempts are refused | unit |
| REQ-08 | CAP-03 | A maintainer saves an anonymised summary that contains the record's client name (any case) | The save is refused with a message naming the anonymised summary field; nothing is saved | unit |
| REQ-09 | CAP-03 | Two maintainers edit the same record, or one save is submitted twice | The later save of a changed record is refused with a notice that the record changed; a repeated identical save creates no duplicate | unit |
| REQ-10 | CAP-03 | A save does not complete within 10 s, or the store is unavailable | A saving state is shown; at 10 s it becomes a failure message; the maintainer's entered values stay on screen for retry | live |
| REQ-11 | CAP-04 | An employee's role or project membership changes in the directory | Their tier changes within 24 h; if the last successful sync is older than 24 h, no one is shown the cleared tier until a sync succeeds, a viewer who would be cleared sees the notice that full details are temporarily unavailable, and app administrators are alerted | live |
| REQ-12 | CAP-04 | The directory is unavailable, or holds no role or membership for a viewer | The viewer gets the anonymised tier; a viewer who would be cleared sees a notice that full details are temporarily unavailable | unit |
| REQ-13 | CAP-04 | Someone not signed in with the company identity reaches the catalogue | No project content is shown; they are sent to sign in | unit |
| REQ-14 | CAP-05 | The product owner or an app administrator opens the adoption report; anyone else tries to | Shows coverage as complete records over client projects in the reference list (last 5 years), a record counting toward a list row when it has the same project key, with the list's as-of date, or "coverage unknown" when no list is loaded; others are refused | live |
| REQ-15 | CAP-05 | A search or a record open happens | A usage event (role, event type, the filters applied, the project key opened, time) is kept with no user identifier and no search text; the report shows, per week, whether a pre-sales user opened a full record, showing zero weeks as zero; if an event cannot be written the user's action still completes and the report marks that week's data as incomplete | unit |
| REQ-16 | CAP-02 | A viewer opens a record and it is not ready within 2 s, or the store is unavailable | A visible loading state is shown; at 10 s it becomes a failure message with a retry; no partial record is shown as if complete, and no hidden field is shown while waiting | live |
| REQ-17 | CAP-05 | Delivery leadership or an app administrator loads or replaces the reference list; anyone else tries to; or a row has no project key, an unknown status, or a row carries a project name or client name column | A fully valid list replaces the previous one and the report shows the new as-of date and the earlier as-of dates; if any row is invalid nothing is saved, the previous list stays in force, and the invalid rows are listed back by project key (by row number when the key is missing) with the reason for each; everyone else is offered no load action and direct attempts are refused | unit |

## journeys

| JRN | Steps | CAPs |
|---|---|---|
| JRN-01 | 1. Pre-sales user signs in. 2. Searches "banking", filters on domain "payments". 3. Opens a closed 2023 project. 4. Sees the client name and full summary and uses it as a reference. 5. The open is counted for that week. | CAP-04, CAP-01, CAP-02, CAP-05 |
| JRN-02 | 1. An intern signs in. 2. Filters on stack "Kotlin". 3. Opens a project. 4. Sees industry, domain, stack, period, status and anonymised summary, no client name. | CAP-04, CAP-01, CAP-02 |
| JRN-03 | 1. A record maintainer starts a record for a closed project. 2. Fills some fields; it saves as a draft. 3. Writes an anonymised summary that names the client; the save is refused. 4. Rewrites it and completes the remaining fields. 5. The record becomes complete and appears to everyone in its tier. | CAP-03 |
| JRN-04 | 1. On day 90 the product owner opens the adoption report. 2. Delivery leadership has loaded the reference list; the product owner reads coverage against it. 3. Reads how many of 13 weeks had a pre-sales full-record open. 4. Compares both with the success and kill thresholds. | CAP-05 |
| JRN-05 | 1. An engineer is added to a project in the directory. 2. Within 24 h they see that project's full record. 3. They leave the project in the directory. 4. Within 24 h they see only the anonymised tier for it. | CAP-04, CAP-02 |

## negative-paths

| REQ | Category | Condition | Required behaviour | Why it matters |
|---|---|---|---|---|
| REQ-04 | waiting / error / unavailable (CAP-01) | Search slow or failing | Searching state, failure at 10 s, retry; no partial list | A silent half-list reads as "we have never done this" |
| REQ-03 | empty (CAP-01) | Nothing matches | Say so, show filters, offer clearing | An empty list without filters looks like an empty catalogue |
| REQ-02 | inference (CAP-01) | Uncleared viewer searches a client name | Project not returned | A hit on a hidden field reveals the client as surely as showing it |
| REQ-16 | waiting / error / unavailable (CAP-02) | Record slow or store down | Loading state, failure at 10 s, retry; no partial record | A half-shown record could look complete or leak a field |
| REQ-06 | unauthorized (CAP-02) | Uncleared viewer opens a direct link | Anonymised fields only; hidden fields not delivered | Links get shared in chat; hiding on screen alone leaks |
| REQ-12 | unavailable / partial / error (CAP-02, CAP-04) | Directory down, or role without membership | Anonymised tier; notice for would-be cleared users | Fail closed: a guessed role could expose a client |
| REQ-13 | unauthorized (CAP-01, CAP-04) | Not signed in | No content; sign-in | The catalogue is internal only |
| REQ-07 | empty / partial / unauthorized (CAP-03) | Incomplete record; edit by anyone who is not a maintainer of it | Draft visible to those who may edit it; edit refused | Half records shown to all would weaken trust and the coverage count |
| REQ-08 | error (CAP-03) | Anonymised summary names the client | Save refused, field named | The anonymised tier must not leak the client |
| REQ-09 | repeat (CAP-03) | Concurrent edit or double submit | Later changed save refused; no duplicate | Silent overwrite loses a maintainer's work |
| REQ-10 | waiting / unavailable (CAP-03) | Save slow or store down | Saving state; failure at 10 s; values kept | Backfill is long typing; losing it kills the backfill |
| REQ-11 | waiting (CAP-04) | Directory change not yet synced | Applied within 24 h; older sync → cleared tier withheld, admins alerted | A leaver keeping client access must be bounded |
| REQ-14 | unauthorized / error (CAP-05) | Non-owner opens report; no reference list | Refused; "coverage unknown" rather than a guessed % | A made-up denominator would fake the success measure |
| REQ-15 | empty / unavailable / partial (CAP-05) | Week without opens; log write fails | Zero shown as zero; action completes; week marked incomplete | Missing data must not count as either success or failure |
| REQ-17 | error / unauthorized / repeat (CAP-05) | Invalid rows, a name column in the list, a loader without the role, a reload | Whole load refused with rows listed back by key; previous list kept; a reload replaces, never appends | The product owner and administrators see this list but are outside the cleared tier, so the list carries no name at all; a half-loaded list would fake the coverage figure |

Not applicable: repeat for CAP-01, CAP-02 (reading the same thing twice changes nothing), CAP-04 (each sync applies the directory's current state, so repeating it changes nothing) and CAP-05 (the measure counts weeks, so repeated opens in one week count once); empty for CAP-02 (only complete records are shown outside maintainers); waiting for CAP-05 (the report reads stored counts; page speed is in `nfr`).

## contracts

| CTR | Provider | Consumer | Logical operation | Field meaning | Invariants | Errors |
|---|---|---|---|---|---|---|
| CTR-01 | Company directory (IT) | Portfolio app | Read each employee's identity, roles (pre-sales, delivery leadership, product owner, app administrator) and project memberships | Identity matches company sign-in; role set; project keys the employee is a member of, matching the project key on the record | The app never writes to the directory; roles and membership are never entered by hand in the app (PDC-04); a missing role or membership means "not cleared" | Directory unavailable or a field missing → REQ-12; sync older than 24 h → REQ-11 |
| CTR-02 | PMO or finance project records (external system) | Portfolio app | Load or replace the reference list of client projects active or closed in the last 5 years, exported from those records by delivery leadership — the coverage denominator | Project key, status, as-of date; no project name and no client name | Only delivery leadership and app administrators can load it; the list never carries a project name or client name, so none can reach a reader outside the cleared tier; a replacement keeps earlier as-of dates in the report history | Rows without a project key, with an unknown status, or with a name column are rejected and listed back to the loader by key (REQ-17) |

**No new boundary** for the adoption report (CAP-05): the product owner and app administrators read it inside the app, so it is a view for people, not a contract between services; its figures are specified in REQ-14 and REQ-15, the reference list it reads in REQ-17, and its audience in nfr Privacy.

## nfr

- **Security:** only the company identity can sign in (REQ-13). Tier is decided on the server for every request from CTR-01 data; hidden fields are never sent to an uncleared viewer (REQ-06) and never searchable by one (REQ-02). Missing or stale role data fails closed (REQ-11, REQ-12).
- **Reliability:** available ≥ 99% of working hours (09:00–19:00 IST, Mon–Fri) per month. A failed save never loses entered values (REQ-10).
- **Performance:** search results within 2 s at p95 with up to 2,000 records; waiting and failure per REQ-04.
- **Observability:** age of last successful directory sync; count of usage-log write failures per week; alert to app administrators when the sync is older than 24 h.
- **Privacy:** the usage log has no user identifier (PDC-04). The log keeps no search text, because free text can carry a client name and the log's readers are outside the cleared tier (PDC-14); it is visible only to the product owner and app administrators (PDC-05) and kept for 400 days (OPQ-02). The directory copy holds only identity, roles and membership. Project keys in the usage log and the reference list are assumed to carry no client name (ASM-06); if that proves false, both store an app-issued alias instead of the key (PDC-16).
- **Untrusted input:** record fields from maintainers are escaped wherever shown; the anonymised summary is validated against the client name (REQ-08); search text is escaped when shown back and is not stored (PDC-14); directory data is validated (an unknown role is no role); reference-list rows are validated for project key and status, and a list that carries a name column is rejected, so no name is stored (CTR-02, REQ-17). Decision: PDC-10.
- **Data flows:**

| Data | From → to | Who can see | Kept | Basis | Decision |
|---|---|---|---|---|---|
| Project records (client name, full and anonymised summary, fields) | Maintainers (delivery leadership, project members) → server store | Full: cleared tier (maintainers are inside it); anonymised: all employees | While the app is in service | not personal (client business data) | PDC-04 |
| Employee identity, roles, membership | Directory → server store | The app for tier decisions; app administrators | Removed within 24 h of leaving the directory (OPQ-02) | legitimate interest | PDC-04 |
| Usage events (role, event type, filters applied, project key opened, time; no user id, no search text) | App → log | Product owner, app administrators | 400 days (OPQ-02) | legitimate interest | PDC-04 |
| Reference list of client projects (project key, status, as-of date; no project name, no client name) | Delivery leadership → server store | Delivery leadership, product owner, app administrators | Until replaced; previous as-of dates kept in report history | not personal | PDC-15 |

- **Migration / compatibility:** N/A — there is no prior system or data format to migrate; the backfill is new entry through CAP-03.
- **Rollback:** a release can be rolled back without losing records or the usage log; the stored data is kept across versions.
- **Operations:** app administrators own the directory sync and its alert; delivery leadership owns the reference list, the backfill, and the map from project key to project name, which stays outside the app.

## constraints

- Roles and project membership come only from the company directory (PDC-04); no hand-maintained lists.
- Internal only: company sign-in; no client-facing access.
- No per-person usage tracking and no search text kept in the usage log (PDC-04, PDC-14).
- The record must be reusable by the later J3–J5 initiatives (PDC-02): one record per project, keyed by the project key the directory uses.

## non-goals

- Project onboarding packs — architecture, team, roles (J3): later initiative on this record.
- HR/Ops joiner checklist and induction (J4): later initiative.
- Commercial information and the project manager's view (J5): later initiative.
- A wiki or document store; this is a structured record, not Confluence.
- Authoring case studies or marketing material; the catalogue points to a reference project.
- Per-project named/confidential flags (PDC-03): two fixed tiers instead.
- Client-facing access.
- **Adjacent live PRDs:** none — `docs/prd/` holds no live PRD, so no line of another initiative is touched.

## assumptions

| ASM | Assumption | Evidence | Dependent REQs | Default if false | Confirm by | Status |
|---|---|---|---|---|---|---|
| ASM-01 | **Kill assumption.** A central project record lets pre-sales find references and the organisation see its projects; pre-sales will use it weekly | assumed — nobody has counted how often pre-sales seeks references today | REQ-01, REQ-05, REQ-15 | Kill at day 90: coverage < 50% or < 4 of 13 weeks | PM, release | overridden — the PM accepts the risk (PDC-13) |
| ASM-02 | Client contracts allow naming the client internally to the cleared tier and using the project as a reference | none | REQ-05, REQ-06 | Client name visible only to delivery leadership; J1 weakens to anonymised references | Legal / contracts, prd gate | overridden — the PM builds on it unconfirmed; if false, the fallback in "Default if false" applies (PDC-20) |
| ASM-03 | The company directory holds the pre-sales, leadership, product owner and administrator roles, and project membership keyed by a project key | none | REQ-11, REQ-12, REQ-05 | A spike (`docs/spike/`) finds another synced source (resourcing or PMO system); hand entry stays excluded | IT / directory admin, prd gate | overridden — the PM builds on it unconfirmed; if false, a spike looks for another synced source (PDC-21) |
| ASM-04 | A named owner commits to backfilling 5 years of project records | none | REQ-07, REQ-14 | 80% coverage is unreachable; the kill line is likely hit — do not build | Delivery leadership, prd gate | overridden — the PM builds on it with no owner named; the default if false is that the kill line is likely hit (PDC-22) |
| ASM-05 | A list of client projects active or closed in the last 5 years exists in PMO or finance records | none | REQ-14 | Delivery leadership compiles and signs one before launch; until then coverage shows "unknown" | Delivery leadership, prd gate | overridden — the PM builds on it unconfirmed; if false, delivery leadership compiles and signs a list before launch (PDC-23) |
| ASM-06 | Project keys are opaque identifiers assigned by the directory and PMO records; they carry no client name or client abbreviation | none | REQ-15, REQ-17 | The usage log and the reference list store an app-issued alias instead of the key; delivery leadership keeps the key-to-alias map outside the app (PDC-16) | IT / directory admin and delivery leadership, prd gate | overridden — the PM builds on it unconfirmed; if a key carries a client name, an app-issued alias replaces it (PDC-24) |
| ASM-07 | Pre-sales will open a named record in at least 10 of 13 weeks (the red-team assumption, the same claim as ASM-01) | none | REQ-05, REQ-15 | Kill at day 90: fewer than 4 of 13 weeks | PM, release | overridden — the PM promotes with this untested and confirms it at release (PDC-17) |

## decisions

| PDC | Decision | Options | Chosen | Why | Source |
|---|---|---|---|---|---|
| PDC-01 | Initiative id | project-portfolio / project-registry / project-onboarding-hub | project-portfolio | Names the record every job depends on; right whichever shape ships | outline, "Initiative id" |
| PDC-02 | Which job ships first | everything / catalogue-first / onboarding-first / no build | catalogue-first (J1 + J2) | Every other job needs a complete project record first; built with the least sensitive data | outline, "Which job ships first, or all together?" |
| PDC-03 | Who sees client identity | all / two tiers / per-project flag / pre-sales and leadership only | Two tiers: all employees see industry, domain, stack, period, status, anonymised summary; client name and full summary only for pre-sales, delivery leadership and that project's members | Keeps both jobs while restricting client identity by default | outline, "Who sees client identity in the catalogue?" |
| PDC-04 | Data kept and role source | directory + per-person log / directory + anonymised log / hand roles / no log | Records in the server store; roles and membership from the directory only; usage as role + event, no user id | Directory roles keep the tiers trustworthy; anonymised usage counts adoption without monitoring people | outline, "What data does the catalogue keep, and where do roles come from?" |
| PDC-05 | Who sees the usage log | — | Product owner and app administrators only | The PM accepted the usage log and its audience with the data choice; the log no longer holds search text (PDC-14) | outline, "What data does the catalogue keep, and where do roles come from?" |
| PDC-06 | Success and kill thresholds | 80% / 10 of 13; looser 60% / 6 of 13; PM's own; take A | Success: ≥ 80% coverage and ≥ 10 of 13 weeks by day 90; kill: < 50% or < 4 of 13 | Ties success to repeated pre-sales use; coverage floor catches an empty catalogue | outline, "Success and kill thresholds" |
| PDC-07 | Keep a reference list of client projects to count coverage, and what it carries | keep with client names / keep without client name / count against drafts only | Keep a list without client name, loaded by delivery leadership (CTR-02); what it carries is set by PDC-15 | Coverage counted against the app's own drafts can be met by creating fewer drafts; leaving the client name out adds no exposure beyond the cleared tier | readiness, "Keep a reference list of client projects to count coverage?" |
| PDC-08 | Incomplete records | show to all marked incomplete / maintainers only | Drafts visible to the people who may edit the record only | Half records shown to all weaken trust; coverage counts complete records only | write-prd |
| PDC-09 | Stale directory sync | keep last known tiers / fail closed after 24 h | Fail closed after 24 h, alert administrators | A leaver's client access must have a bound; pre-sales losing names for a day is the lesser harm | write-prd |
| PDC-10 | Untrusted input handling | — | Escape all maintainer and search text when shown; validate anonymised summary, directory data and reference rows | Shown text from people must not run as markup; the anonymised tier must not leak a name | write-prd |
| PDC-11 | Search over hidden fields | search all fields for all / only fields the viewer can see | Only fields the viewer can see | A hit on a hidden client name reveals it (follows from PDC-03) | write-prd |
| PDC-12 | Who maintains records, and whether maintainers see client names | delivery leadership + project members (inside the cleared tier) / dedicated maintainer role that sees every client / cleared people edit, a separate role sees anonymised fields only | Delivery leadership edits any record; project members edit their own project's record; no one outside the cleared tier sees a client name | Keeps one rule — only the cleared tier sees client identity; a wider maintainer role can be added by a later revision if the backfill proves too slow | readiness, "Who maintains records, and do maintainers see client names?" |
| PDC-13 | When the main claim (pre-sales use weekly) is tested | spike before the prd gate / accept untested and confirm at release / PM confirms at the prd gate | Accept the claim as untested; confirm at release by the day-90 measure (PDC-06); risk recorded in ASM-01 | No delay; the kill line already defines what happens if the claim is false | readiness, "When is the main claim (pre-sales will use it weekly) tested?" |
| PDC-14 | Whether the usage log keeps search text | stop keeping it / keep it and accept the exposure / keep it with client-name matches masked | Stop keeping search text: the log keeps role, event type, filters applied, project key opened and time, with no user id | Pre-sales may type a client name; the log's readers are outside the cleared tier, and neither success measure uses search text | readiness, "Should the usage log keep what people type into search?" |
| PDC-15 | What the reference list carries to name a project | keep project name, checked against names in records / drop the project name / keep the name for delivery leadership only | Drop the project name: the list carries project key, status and as-of date only; delivery leadership keeps the key-to-name map outside the app | A name check against existing records cannot see projects that have no record yet, which are the ones coverage counts; coverage needs only a count | readiness, "What may the reference list carry to name a project?" |
| PDC-16 | Whether a project key can carry a client name | assume keys are opaque, fallback alias / app-issued alias always / accept keys may carry a client name | Assume project keys are opaque (ASM-06), confirmed at the prd gate; if false, the usage log and the reference list use an app-issued alias | The usage log and the reference list store keys read by people outside the cleared tier; a quick check of existing keys settles it, and the alias is the named fallback | readiness, "Can a project key carry a client name?" |
| PDC-17 | Which candidate is promoted | candidate 1 / neither — revise | Promote this shape | The PM chose to promote; readiness found every material row passing | promote |
| PDC-18 | How the readiness loop ends at its round cap | accept / extend / upstream / stop | Accept: the app repo is not yet in the service catalogue; it is added before grounding (settled as two repos in PDC-25) | Only a non-material row (seams match the catalogue) was left and revising this PRD cannot fix it | readiness, "Round 5 is the cap: how does this loop end?" |
| PDC-19 | Red-team verdict | rival: read roles and membership live from the directory, no stored copy / skip | A rival was named and not drafted; this shape stands (skip recorded) | The PM chose to skip the rival (readiness Q9), having accepted at the cap and promoted; the rival would remove the stored directory copy and its 24 h sync, and that copy stays unchallenged | readiness, "Draft the rival, or promote without one?" |
| PDC-20 | Whether client contracts allow naming the client internally (ASM-02) | close as confirmed / override and build on it / stay open for Legal | Override: build on it unconfirmed; if false, the client name is visible only to delivery leadership and J1 weakens to anonymised references | Same route as the main claim (PDC-13), and the fallback limits the damage | readiness, "Do client contracts allow naming the client internally?" |
| PDC-21 | Whether the directory holds the roles and membership (ASM-03) | close as confirmed / override and build on it / stay open for IT | Override: build on it unconfirmed; if false, a spike (`docs/spike/`) looks for another synced source and hand entry stays excluded | No wait on IT; the spike is the named response, though a wrong guess changes the sync design | readiness, "Does the company directory hold the roles and project membership the app needs?" |
| PDC-22 | Whether a backfill owner exists (ASM-04, the kill assumption) | close as confirmed / override with no owner / stay open for delivery leadership | Override: build on it with no owner named; the default if false stays as written — 80% coverage is unreachable and the kill line is likely hit | The PM accepted the risk against the recommendation to ask delivery leadership first; the PRD's own default is "do not build" if no owner appears | readiness, "Is there a named owner for the 5-year backfill?" |
| PDC-23 | Whether a client project list exists (ASM-05) | close as confirmed / override and build on it / stay open for PMO or finance | Override: build on it unconfirmed; if false, delivery leadership compiles and signs a list before launch and coverage shows "unknown" until then | The fallback is cheap and delays a number, not the build | readiness, "Does a list of client projects from the last 5 years exist?" |
| PDC-24 | Whether project keys carry no client name (ASM-06) | close as confirmed after a sample check / override and build on it / alias from the start | Override: build on it unconfirmed; if a key carries a client name, the usage log and the reference list store an app-issued alias (PDC-16) | The PM accepted the risk against the recommendation to check a sample first; the alias is the named response | readiness, "Do project keys carry no client name?" |
| PDC-25 | Which repos host the portfolio app (replaces the one-app-repo default of PDC-18) | two repos, api owns server-side behaviour and web owns visible states / keep one repo, web out of scope / two repos, web deferred | Two repos: project-portfolio-api owns the server-side behaviour; project-portfolio-web owns the visible states of REQ-03, REQ-04, REQ-10 and REQ-16; both catalogue entries move from planned to live before the spec gate | The catalogue already lists both repos with matching stacks; only a frontend can render the visible states; keeping hidden fields off the client stays a server-side rule (REQ-06). Scope and journeys are unchanged | grounding (tarento-sdd-poc/project-portfolio-api), "Which repo hosts the portfolio app?" |

**Challenge** (carried from the outline):

| Check | Verdict | Question | Evidence |
|---|---|---|---|
| C1 Job, not solution | asked | Which job ships first | Five jobs bundled; PM chose J1 + J2 |
| C2 Why now | settled | — | No trigger; harm low but compounding |
| C3 Solution vs job fork | asked | Which job ships first | Four shapes incl. no-build; PM chose catalogue-first |
| C4 Actors can act | asked | Who sees client identity; What data the catalogue keeps | Client identity exposed internally; roles, records and usage kept |
| C5 Adjacent / non-goals | settled | — | No live PRD in `docs/prd/` |
| C6 Kill assumption | asked | Success and kill thresholds | Main claim assumed; checkable facts in ASM-02..ASM-05 |
| C7 Success measurable | asked | Success and kill thresholds | Coverage + weekly pre-sales use, 90 days, adoption report |

## seams

| Actor | Repo / system | Owns |
|---|---|---|
| Product manager | tarento-sdd-poc/tarento-sdd-poc-meta | This PRD, success and kill thresholds |
| Portfolio app team | tarento-sdd-poc/project-portfolio-api (python-backend) | Server-side behaviour: records, tiers, search, directory sync, usage log, adoption report, reference list (REQ-01, REQ-02, REQ-05..REQ-09, REQ-11..REQ-15, REQ-17, and the server side of REQ-03, REQ-04, REQ-10, REQ-16) |
| Portfolio app team | tarento-sdd-poc/project-portfolio-web (nextjs-frontend) | The visible states: searching (REQ-04), empty result (REQ-03), saving with kept values (REQ-10), record loading (REQ-16) |
| IT / directory admin | Company directory (external) | Roles and membership (CTR-01) |
| Delivery leadership | Reference list (CTR-02); backfill | Coverage denominator and record entry |

## open-questions

| OPQ | Question | Owner | Blocking | Required by | Default |
|---|---|---|---|---|---|
| OPQ-02 | How long are the usage log and the directory copy kept? | PM | no | spec | Usage log 400 days; directory data removed within 24 h of leaving the directory |

## manifest

```json
{
  "id": "project-portfolio",
  "supersedes": null,
  "read": [
    "docs/outline/project-portfolio.md",
    "docs/readiness/project-portfolio/questions.md",
    "docs/readiness/project-portfolio/report.md",
    "config/service-catalog-tarento-sdd-poc.yaml"
  ],
  "outline_questions": [
    "Q1",
    "Q2",
    "Q3",
    "Q4",
    "Q5"
  ],
  "ids": {
    "caps": [
      {
        "id": "CAP-01",
        "journeys": [
          "JRN-01",
          "JRN-02"
        ]
      },
      {
        "id": "CAP-02",
        "journeys": [
          "JRN-01",
          "JRN-02",
          "JRN-05"
        ]
      },
      {
        "id": "CAP-03",
        "journeys": [
          "JRN-03"
        ]
      },
      {
        "id": "CAP-04",
        "journeys": [
          "JRN-01",
          "JRN-02",
          "JRN-05"
        ]
      },
      {
        "id": "CAP-05",
        "journeys": [
          "JRN-01",
          "JRN-04"
        ]
      }
    ],
    "reqs": [
      {
        "id": "REQ-01",
        "cap": "CAP-01",
        "evidence": "live",
        "journeys": [
          "JRN-01",
          "JRN-02"
        ]
      },
      {
        "id": "REQ-02",
        "cap": "CAP-01",
        "evidence": "unit",
        "journeys": [
          "JRN-02"
        ]
      },
      {
        "id": "REQ-03",
        "cap": "CAP-01",
        "evidence": "live",
        "journeys": [
          "JRN-01"
        ]
      },
      {
        "id": "REQ-04",
        "cap": "CAP-01",
        "evidence": "live",
        "journeys": [
          "JRN-01"
        ]
      },
      {
        "id": "REQ-05",
        "cap": "CAP-02",
        "evidence": "live",
        "journeys": [
          "JRN-01",
          "JRN-05"
        ]
      },
      {
        "id": "REQ-06",
        "cap": "CAP-02",
        "evidence": "unit",
        "journeys": [
          "JRN-02",
          "JRN-05"
        ]
      },
      {
        "id": "REQ-07",
        "cap": "CAP-03",
        "evidence": "unit",
        "journeys": [
          "JRN-03"
        ]
      },
      {
        "id": "REQ-08",
        "cap": "CAP-03",
        "evidence": "unit",
        "journeys": [
          "JRN-03"
        ]
      },
      {
        "id": "REQ-09",
        "cap": "CAP-03",
        "evidence": "unit",
        "journeys": [
          "JRN-03"
        ]
      },
      {
        "id": "REQ-10",
        "cap": "CAP-03",
        "evidence": "live",
        "journeys": [
          "JRN-03"
        ]
      },
      {
        "id": "REQ-11",
        "cap": "CAP-04",
        "evidence": "live",
        "journeys": [
          "JRN-05"
        ]
      },
      {
        "id": "REQ-12",
        "cap": "CAP-04",
        "evidence": "unit",
        "journeys": [
          "JRN-01",
          "JRN-02"
        ]
      },
      {
        "id": "REQ-13",
        "cap": "CAP-04",
        "evidence": "unit",
        "journeys": [
          "JRN-01",
          "JRN-02"
        ]
      },
      {
        "id": "REQ-14",
        "cap": "CAP-05",
        "evidence": "live",
        "journeys": [
          "JRN-04"
        ]
      },
      {
        "id": "REQ-15",
        "cap": "CAP-05",
        "evidence": "unit",
        "journeys": [
          "JRN-01",
          "JRN-04"
        ]
      },
      {
        "id": "REQ-16",
        "cap": "CAP-02",
        "evidence": "live",
        "journeys": [
          "JRN-01",
          "JRN-02"
        ]
      },
      {
        "id": "REQ-17",
        "cap": "CAP-05",
        "evidence": "unit",
        "journeys": [
          "JRN-04"
        ]
      }
    ],
    "journeys": [
      "JRN-01",
      "JRN-02",
      "JRN-03",
      "JRN-04",
      "JRN-05"
    ],
    "contracts": [
      {
        "id": "CTR-01",
        "provider": "company-directory",
        "consumer": "portfolio-app"
      },
      {
        "id": "CTR-02",
        "provider": "pmo-finance-records",
        "consumer": "portfolio-app"
      }
    ],
    "open_questions": [
      {
        "id": "OPQ-02",
        "owner": "PM",
        "blocking": false,
        "required_by": "spec",
        "default": "Usage log 400 days; directory data removed within 24 h of leaving the directory"
      }
    ]
  },
  "negative_paths": {
    "CAP-01": {
      "error": "REQ-04",
      "empty": "REQ-03",
      "unavailable": "REQ-04",
      "waiting": {
        "req": "REQ-04",
        "bound": "10 s"
      },
      "repeat": "n/a: reading the same search twice changes nothing",
      "unauthorized": "REQ-13",
      "partial": "REQ-04"
    },
    "CAP-02": {
      "error": "REQ-16",
      "empty": "n/a: only complete records are shown outside maintainers",
      "unavailable": "REQ-16",
      "waiting": {
        "req": "REQ-16",
        "bound": "10 s"
      },
      "repeat": "n/a: opening a record twice changes nothing",
      "unauthorized": "REQ-06",
      "partial": "REQ-12"
    },
    "CAP-03": {
      "error": "REQ-08",
      "empty": "REQ-07",
      "unavailable": "REQ-10",
      "waiting": {
        "req": "REQ-10",
        "bound": "10 s"
      },
      "repeat": "REQ-09",
      "unauthorized": "REQ-07",
      "partial": "REQ-07"
    },
    "CAP-04": {
      "error": "REQ-12",
      "empty": "REQ-12",
      "unavailable": "REQ-12",
      "waiting": {
        "req": "REQ-11",
        "bound": "24 h"
      },
      "repeat": "n/a: each sync applies the directory's current state, so repeating it changes nothing",
      "unauthorized": "REQ-13",
      "partial": "REQ-12"
    },
    "CAP-05": {
      "error": "REQ-14",
      "empty": "REQ-15",
      "unavailable": "REQ-15",
      "waiting": "n/a: the report reads stored counts; page speed is in nfr",
      "repeat": "n/a: the measure counts weeks, so repeated opens in one week count once",
      "unauthorized": "REQ-14",
      "partial": "REQ-15"
    }
  },
  "success": {
    "counted_by": "actor",
    "counted": "(a) share of client projects active or closed in the last 5 years with a complete record entered by maintainers; (b) weeks in which a pre-sales user opens at least one full record",
    "threshold": "(a) >= 80%; (b) >= 10 of 13 weeks; kill: < 50% or < 4 of 13",
    "window": "first 90 days after launch",
    "lands_in": "pm-notes"
  },
  "data_flows": [
    {
      "data": "project records including client name and full summary",
      "from": "record maintainers",
      "to": "server-store",
      "who_can_see": "full: cleared tier (maintainers are inside it); anonymised: all employees",
      "retention": "while the app is in service",
      "basis": "not-personal",
      "decision": "PDC-04"
    },
    {
      "data": "employee identity, roles and project membership",
      "from": "company directory",
      "to": "server-store",
      "who_can_see": "the app for tier decisions; app administrators",
      "retention": "removed within 24 h of leaving the directory",
      "basis": "legitimate-interest",
      "decision": "PDC-04"
    },
    {
      "data": "usage events: role, event type, filters applied, project key opened, time; no user id, no search text",
      "from": "portfolio app",
      "to": "log",
      "who_can_see": "product owner and app administrators",
      "retention": "400 days",
      "basis": "legitimate-interest",
      "decision": "PDC-04"
    },
    {
      "data": "reference list of client projects (key, status, as-of date; no project name, no client name)",
      "from": "delivery leadership",
      "to": "server-store",
      "who_can_see": "delivery leadership, product owner, app administrators",
      "retention": "until replaced; as-of dates kept in report history",
      "basis": "not-personal",
      "decision": "PDC-15"
    }
  ],
  "untrusted_input": [
    {
      "input": "record fields entered by maintainers",
      "used_where": "rendered to employees in both tiers",
      "handling": "escaped",
      "decision": "PDC-10"
    },
    {
      "input": "anonymised summary",
      "used_where": "rendered to all employees",
      "handling": "validated",
      "decision": "PDC-10"
    },
    {
      "input": "search text",
      "used_where": "rendered back to the searcher; not stored",
      "handling": "escaped",
      "decision": "PDC-10"
    },
    {
      "input": "directory roles and membership",
      "used_where": "stored; decides tier",
      "handling": "validated",
      "decision": "PDC-10"
    },
    {
      "input": "reference list rows",
      "used_where": "stored; counted in the adoption report; carries no name",
      "handling": "validated",
      "decision": "PDC-10"
    }
  ],
  "nfr": {
    "areas": {
      "security": "specified",
      "reliability": "specified",
      "performance": "specified",
      "observability": "specified",
      "privacy": "specified",
      "migration": "n/a",
      "rollback": "specified",
      "operations": "specified"
    }
  },
  "adjacent": [],
  "exposures": [
    {
      "what": "client name and full project summary",
      "who": "pre-sales, delivery leadership and members of that project (record maintainers are drawn from these)",
      "decision": "PDC-12"
    },
    {
      "what": "industry, domain, tech stack, period, status and anonymised summary",
      "who": "all employees including interns and contractors",
      "decision": "PDC-03"
    }
  ],
  "assumptions": [
    {
      "id": "ASM-01",
      "evidence": "assumed",
      "kills_shape": true,
      "confirm_by": {
        "who": "PM",
        "stage": "release"
      },
      "status": "overridden",
      "status_note": "The PM accepts building on the untested main claim and confirms it at release by the day-90 measure (PDC-13)."
    },
    {
      "id": "ASM-02",
      "evidence": "none",
      "kills_shape": false,
      "confirm_by": {
        "who": "Legal / contracts",
        "stage": "prd-gate"
      },
      "status": "overridden",
      "status_note": "The PM builds on it unconfirmed; if false, the fallback in \"Default if false\" applies."
    },
    {
      "id": "ASM-03",
      "evidence": "none",
      "kills_shape": false,
      "confirm_by": {
        "who": "IT / directory admin",
        "stage": "prd-gate"
      },
      "status": "overridden",
      "status_note": "The PM builds on it unconfirmed; if false, a spike looks for another synced source."
    },
    {
      "id": "ASM-04",
      "evidence": "none",
      "kills_shape": true,
      "confirm_by": {
        "who": "delivery leadership",
        "stage": "prd-gate"
      },
      "status": "overridden",
      "status_note": "The PM builds on it with no owner named; the default if false is that the kill line is likely hit."
    },
    {
      "id": "ASM-05",
      "evidence": "none",
      "kills_shape": false,
      "confirm_by": {
        "who": "delivery leadership",
        "stage": "prd-gate"
      },
      "status": "overridden",
      "status_note": "The PM builds on it unconfirmed; if false, delivery leadership compiles and signs a list before launch."
    },
    {
      "id": "ASM-06",
      "evidence": "none",
      "kills_shape": false,
      "confirm_by": {
        "who": "IT / directory admin",
        "stage": "prd-gate"
      },
      "status": "overridden",
      "status_note": "The PM builds on it unconfirmed; if a key carries a client name, an app-issued alias replaces it."
    },
    {
      "id": "ASM-07",
      "evidence": "none",
      "kills_shape": true,
      "confirm_by": {
        "who": "PM",
        "stage": "release"
      },
      "status": "overridden",
      "status_note": "The PM promotes with the weekly-use claim untested and confirms it at release by the day-90 measure (PDC-17)."
    }
  ],
  "decisions": [
    {
      "id": "PDC-01",
      "kind": "scope",
      "source_stage": "outline",
      "q": "Q1"
    },
    {
      "id": "PDC-02",
      "kind": "shape",
      "source_stage": "outline",
      "q": "Q2"
    },
    {
      "id": "PDC-03",
      "kind": "exposure",
      "source_stage": "outline",
      "q": "Q3"
    },
    {
      "id": "PDC-04",
      "kind": "data-flow",
      "source_stage": "outline",
      "q": "Q4"
    },
    {
      "id": "PDC-05",
      "kind": "exposure",
      "source_stage": "outline",
      "q": "Q4"
    },
    {
      "id": "PDC-06",
      "kind": "success",
      "source_stage": "outline",
      "q": "Q5"
    },
    {
      "id": "PDC-07",
      "kind": "data-flow",
      "source_stage": "readiness",
      "q": "Q2"
    },
    {
      "id": "PDC-08",
      "kind": "user-visible",
      "source_stage": "write-prd"
    },
    {
      "id": "PDC-09",
      "kind": "user-visible",
      "source_stage": "write-prd"
    },
    {
      "id": "PDC-10",
      "kind": "security-handling",
      "source_stage": "write-prd"
    },
    {
      "id": "PDC-11",
      "kind": "user-visible",
      "source_stage": "write-prd"
    },
    {
      "id": "PDC-12",
      "kind": "exposure",
      "source_stage": "readiness",
      "q": "Q1"
    },
    {
      "id": "PDC-13",
      "kind": "success",
      "source_stage": "readiness",
      "q": "Q3"
    },
    {
      "id": "PDC-14",
      "kind": "exposure",
      "source_stage": "readiness",
      "q": "Q4"
    },
    {
      "id": "PDC-15",
      "kind": "data-flow",
      "source_stage": "readiness",
      "q": "Q5"
    },
    {
      "id": "PDC-16",
      "kind": "exposure",
      "source_stage": "readiness",
      "q": "Q6"
    },
    {
      "id": "PDC-17",
      "kind": "promote",
      "source_stage": "promote"
    },
    {
      "id": "PDC-18",
      "kind": "prd-escalation",
      "source_stage": "readiness",
      "q": "Q7"
    },
    {
      "id": "PDC-19",
      "kind": "red-team-skip",
      "source_stage": "readiness",
      "q": "Q9"
    },
    {
      "id": "PDC-20",
      "kind": "promote",
      "source_stage": "readiness",
      "q": "Q10"
    },
    {
      "id": "PDC-21",
      "kind": "promote",
      "source_stage": "readiness",
      "q": "Q11"
    },
    {
      "id": "PDC-22",
      "kind": "promote",
      "source_stage": "readiness",
      "q": "Q12"
    },
    {
      "id": "PDC-23",
      "kind": "promote",
      "source_stage": "readiness",
      "q": "Q13"
    },
    {
      "id": "PDC-24",
      "kind": "promote",
      "source_stage": "readiness",
      "q": "Q14"
    },
    {
      "id": "PDC-25",
      "kind": "scope",
      "source_stage": "grounding",
      "q": "Q2",
      "repo": "tarento-sdd-poc/project-portfolio-api"
    }
  ],
  "challenge": {
    "C1": "asked",
    "C2": "settled",
    "C3": "asked",
    "C4": "asked",
    "C5": "settled",
    "C6": "asked",
    "C7": "asked"
  },
  "promote": {
    "q": "Q8",
    "chosen_n": 1,
    "readiness_recommended": 1,
    "why": "A \u2014 Promote candidate 1",
    "answers": []
  },
  "handoff": {
    "stage": "write-prd",
    "outcome": "promoted",
    "next": "prd-pr-action",
    "forge": {
      "title": "prd: project-portfolio",
      "body-from": "docs/prd/project-portfolio.md",
      "includable": [
        "docs/prd/project-portfolio.md",
        "docs/readiness/project-portfolio/report.md",
        "docs/readiness/project-portfolio/questions.md"
      ]
    }
  }
}
```
