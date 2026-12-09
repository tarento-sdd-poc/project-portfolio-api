---
contract-version: 3
skill: write-tests
skill-version: 3.0.0-rc.7
profile: github
kind: initiative
repo: tarento-sdd-poc/project-portfolio-api
role: quality-engineer
lane: spec
model: claude-sonnet-5-5
---

# Test cases — project-portfolio

Written for the software engineer who turns each case into an executable test, and the reviewer who checks it. Every case is observed at the HTTP surface, the directory sync run, the reference-list upload, the token command or the retention command, in the spec's terms. Round 3: revised with the spec after the round 2 review (maintainer rights while the copy is stale, search text kept out of logs, broader purge, record and report shapes, never-synced sync failure).

## cases

### TCS-01 — BEH-01 happy

- covers: ACT-01, TSK-W3-03
- given: a pre-sales viewer with a valid token, and complete records for banking/payments (client Acme Bank) and healthcare/claims
- when: they search with text "banking" and filter domain "payments"
- then: only the banking/payments record is listed with industry, domain, stack, period, status and anonymised summary, plus its client name and full summary because the viewer is cleared; the response carries meta.notice null

### TCS-02 — BEH-01 negative

- covers: ACT-01
- given: any signed-in viewer and records that do not match the filters
- when: they search text "zzz-nothing" with status "closed"
- then: the response is a success with an empty list and no error, so the web client can show its empty-result state

### TCS-03 — BEH-01 happy

- covers: ACT-01, TSK-W3-03
- given: a signed-in viewer and complete records with different stacks and periods (one 2024-01 to 2024-06, one 2025-03 to ongoing)
- when: they search with filter stack set to one record's stack, then with period_from 2025-01-01 and period_to 2025-12-31
- then: the stack filter lists only records with that stack; the period filter lists the record whose period overlaps the range, including the ongoing one, and not the record that ended in 2024

### TCS-04 — BEH-01 negative

- covers: ACT-01, TSK-W3-01
- given: a signed-in viewer, one complete record and one draft record that both match the filters
- when: they search with those filters
- then: only the complete record is listed; the draft is not

### TCS-05 — BEH-02 negative

- covers: ACT-02, TSK-W3-01
- given: an uncleared employee, and a record whose client name "Acme Bank" appears in no anonymised field
- when: they search text "Acme Bank", and then text found only in the full summary
- then: both searches return an empty list

### TCS-06 — BEH-02 happy

- covers: ACT-02, TSK-W3-01
- given: the same record, a pre-sales viewer, and a member of a different project
- when: each searches "Acme Bank"
- then: the pre-sales viewer gets the record; the member of the other project gets an empty list (clearance is per project); a member of the record's own project also gets it

### TCS-07 — BEH-03 happy

- covers: ACT-03, TSK-W3-03
- given: a member of project PRJ-1042 whose record is complete
- when: they open PRJ-1042
- then: the record body has the anonymised fields and also client_name and full_summary, and meta.editable is true

### TCS-08 — BEH-04 negative

- covers: ACT-04, TSK-W3-01
- given: an uncleared employee holding a shared direct link to PRJ-1042
- when: they open PRJ-1042
- then: the response succeeds with the anonymised fields only; the keys client_name and full_summary are absent from the body, not null; meta.editable is false

### TCS-09 — BEH-04 negative

- covers: ACT-04, TSK-W1-03
- given: an uncleared employee, and a store that is unavailable
- when: they open PRJ-1042 while the store is down
- then: 503 with code unavailable and retryable true, with no client name, no full summary and no partial record in the body

### TCS-10 — BEH-04 negative

- covers: ACT-04
- given: an uncleared employee
- when: they open a project key that does not exist
- then: 404 with code not_found and retryable false, and no client name or full summary anywhere in the body

### TCS-11 — BEH-05 happy

- covers: ACT-05, TSK-W3-02
- given: a member of PRJ-1042 who supplies only some required fields
- when: they save PRJ-1042 at version 0 with a request id
- then: 200 with the record as a draft (status_state draft), meta.incomplete true and meta.editable true; the member sees it when they read it, and it is not in the search results of an uncleared employee

### TCS-12 — BEH-05 happy

- covers: ACT-05, TSK-W3-02
- given: delivery leadership and a member of PRJ-1042, each with a complete body
- when: each saves a record (leadership for a key they are not a member of)
- then: both saves return 200 with the complete FullRecord and meta.incomplete false

### TCS-13 — BEH-05 negative

- covers: ACT-05
- given: an employee who is not delivery leadership and not a member of PRJ-1042
- when: they try to save PRJ-1042 and then read it
- then: the save is refused with 403 forbidden and nothing is stored; the read shows meta.editable false

### TCS-14 — BEH-05 negative

- covers: ACT-14, TSK-W3-01
- given: a draft record, and a non-maintainer of it
- when: the non-maintainer searches for it and opens it
- then: it is not listed in the search, and the open returns not found rather than the draft

### TCS-15 — BEH-05 negative

- covers: ACT-14, TSK-W4-02
- given: a loaded reference list of 10 rows whose keys include one draft record's key and 3 complete records
- when: the product owner opens the adoption report
- then: coverage counts only the complete records: 30%, not 40%

### TCS-16 — BEH-06 negative

- covers: ACT-06
- given: a record with client name "Acme Bank"
- when: a maintainer saves it with anonymised summary "Built for ACME bank"
- then: 422 validation with fields naming anonymised_summary, and the stored record is unchanged

### TCS-17 — BEH-06 happy

- covers: ACT-06
- given: a maintainer and a summary containing markup characters such as <b>hi</b> and no client name
- when: they save and then read the record
- then: the save succeeds and the read returns the text exactly as given inside the JSON, with no markup built by the API

### TCS-18 — BEH-07 negative

- covers: ACT-07, TSK-W1-02
- given: two maintainers both holding PRJ-1042 at version 3, the first has saved a change
- when: the second saves with version 3 and a new request id
- then: 409 record_changed and the stored record keeps the first change

### TCS-19 — BEH-07 happy

- covers: ACT-07, TSK-W1-02
- given: a save with request id R sent once at version 3, then sent again with the same request id R
- when: the second request arrives
- then: it returns the first result, the record still has one row at the version the first save produced, and the version was incremented once

### TCS-20 — BEH-07 happy

- covers: ACT-07
- given: a record at version 3
- when: a maintainer saves with version 3 and a new request id
- then: 200 and the record is now at version 4

### TCS-21 — BEH-08 happy

- covers: ACT-08, TSK-W2-01
- given: an engineer not a member of PRJ-1042 who sees it anonymised, then added to PRJ-1042 in the directory source
- when: the directory sync runs and they open PRJ-1042, then they are removed from the source, the sync runs again and they open it
- then: first they see the full record, then only the anonymised record

### TCS-22 — BEH-08 negative

- covers: ACT-15, TSK-W2-02
- given: the last successful sync recorded 25 hours ago, a pre-sales viewer, and a log capture
- when: they search for text found only in a client name
- then: anonymised results with that record absent, meta.notice full_details_unavailable, and one ERROR log line sync.stale written by the search itself without anyone calling the sync status

### TCS-23 — BEH-08 negative

- covers: ACT-15, TSK-W2-02
- given: the copy stale as above, a log capture and a stub clock
- when: three searches arrive within the alert interval, then one arrives after the interval has passed
- then: the sync.stale line is logged once for the first three and again for the one after the interval

### TCS-24 — BEH-08 negative

- covers: ACT-15, TSK-W2-02
- given: a directory that has never been synced (no last success recorded) and a pre-sales viewer
- when: they search and open PRJ-1042
- then: they get the anonymised tier, the notice full_details_unavailable is present, and sync status reports stale true

### TCS-25 — BEH-08 negative

- covers: ACT-15, TSK-W2-01
- given: a copy last synced 25 hours ago, an unreadable directory source and a log capture
- when: the directory sync runs
- then: it exits non-zero, logs an ERROR line sync.stale, and leaves the copy and last success time unchanged; with a copy only 2 hours old the same failure exits non-zero without the sync.stale line

### TCS-26 — BEH-08 happy

- covers: ACT-15, TSK-W2-02
- given: an app administrator, a recent sync, and an employee
- when: each asks for the sync status
- then: the administrator gets last success time, age in hours and stale false (stale true when 25 hours old, and last success null with age null and stale true when never synced); the employee gets 403

### TCS-27 — BEH-09 negative

- covers: ACT-09, TSK-W2-02
- given: a signed-in person absent from the directory copy, and another whose only role is an unknown name
- when: each searches for text found only in a client name and opens PRJ-1042
- then: both get the anonymised tier, the record is absent from search, and the open has no client_name or full_summary key; neither gets a notice because neither would be cleared

### TCS-28 — BEH-09 negative

- covers: ACT-09
- given: a pre-sales person in the copy, and a directory source that cannot be read at the next sync
- when: the sync fails and, after the copy passes 24 hours, they open PRJ-1042
- then: they get the anonymised record and meta.notice full_details_unavailable

### TCS-29 — CTR-01 negative

- covers: ACT-08, TSK-W2-01
- given: a stored directory copy, and a directory source that is missing or malformed
- when: the directory sync runs
- then: it exits non-zero, the stored copy and last success time are unchanged, and the failure is recorded with its error and attempt time

### TCS-30 — CTR-01 negative

- covers: TSK-W2-01, ACT-09
- given: a directory source listing a person with the roles pre_sales and an unknown role, and another with only an unknown role
- when: the sync runs and each searches for text found only in a client name
- then: the unknown role is dropped: the first person is still cleared (pre_sales) and finds the record, the second gets an empty list

### TCS-31 — CTR-01 happy

- covers: TSK-W2-01
- given: a stored copy with person A, and a new snapshot without A and with person B
- when: the sync runs
- then: B is present and A is gone from what the API treats as the directory, so A is anonymised on the next request

### TCS-32 — BEH-10 negative

- covers: ACT-10, TSK-W1-03
- given: no token, a token with a bad signature, and an expired token
- when: each calls search and a project read
- then: each gets 401 unauthenticated with retryable false and no project content

### TCS-33 — BEH-10 happy

- covers: TSK-W1-03
- given: no token, and a token minted by the token command for a seeded identity
- when: a call to the health probe, then a search with the minted token
- then: the health probe succeeds without a token and the search succeeds with the minted token

### TCS-34 — BEH-10 negative

- covers: TSK-W1-03
- given: a handler that takes longer than the 10 second limit
- when: a signed-in viewer searches
- then: 504 timeout with retryable true and no list, and every error body has code, message and retryable

### TCS-35 — BEH-11 happy

- covers: ACT-11, TSK-W4-02
- given: a loaded reference list of 10 rows as of 2026-12-01 (earlier list as of 2026-06-01) and 4 complete records whose keys are in it
- when: the product owner opens the adoption report
- then: coverage is 40.0 (percent) with as-of 2026-12-01 and the earlier as-of 2026-06-01, and each weekly entry has the week, presales_full_open and complete

### TCS-36 — BEH-11 negative

- covers: ACT-11
- given: no list loaded, and an ordinary employee
- when: the product owner opens the report, and the employee tries to
- then: the report shows coverage unknown with no percentage, and the employee gets 403

### TCS-37 — BEH-12 happy

- covers: ACT-12, TSK-W2-03, TSK-W3-03
- given: a pre-sales viewer, records for industry banking, and usage events read back
- when: they search with filter industry banking and text "Acme", and open PRJ-1042
- then: two events are stored (search, open) with role pre_sales, event type, filters {industry: banking}, project key on the open, tier full on the open and a time, with no user identifier and no search text; the search event's tier is full because the result held a full record

### TCS-38 — BEH-12 negative

- covers: ACT-12, TSK-W2-03
- given: a viewer with roles delivery_leadership and product_owner, and one with no role
- when: each searches
- then: the stored roles are delivery_leadership (first in the fixed order) and none

### TCS-39 — BEH-12 negative

- covers: ACT-12, TSK-W3-03, TSK-W2-03
- given: a signed-in viewer and records that hold industry banking
- when: they search with industry "Acme Bank" and a period bound
- then: the search succeeds with an empty list, the event stores the industry value as other and keeps the period bound

### TCS-40 — BEH-12 negative

- covers: ACT-12, TSK-W2-03
- given: a usage store that fails on write
- when: a viewer searches
- then: the search still succeeds, the failure is logged, and the week is reported with complete false

### TCS-41 — BEH-12 happy

- covers: ACT-12, TSK-W4-02
- given: a pre-sales viewer who opened full records three times in week 5 and none in week 6, and a week with a failed usage write
- when: the product owner reads the weekly series
- then: week 5 shows presales_full_open true once, week 6 shows false (zero as false), the failed week shows complete false, and 13 weeks are returned unless a weeks value is given

### TCS-42 — BEH-12 negative

- covers: ACT-17, TSK-W4-02, TSK-W2-03
- given: a pre-sales viewer who opens PRJ-1042 in week 5 while the sync is 25 hours old and again in week 6 after a sync
- when: the product owner reads the weekly series
- then: week 5 shows presales_full_open false because that open was served anonymised (stored tier anonymised), and week 6 shows true

### TCS-43 — BEH-12 happy

- covers: ACT-16, TSK-W2-03, TSK-W1-02
- given: usage events, failed-write counts and idempotency save records 401 and 399 days old
- when: the retention purge command runs
- then: the 401-day usage events, failed-write counts and save records are deleted and the 399-day ones remain

### TCS-44 — CTR-02 happy

- covers: ACT-13, TSK-W4-01
- given: delivery leadership and a valid CSV with header project_key,status and as_of 2026-12-01, with a previous list loaded
- when: they upload it
- then: 200 with as_of, the row count and history_as_of listing the earlier dates; the new list replaces the old one rather than adding to it

### TCS-45 — CTR-02 negative

- covers: ACT-13, TSK-W4-01
- given: a CSV with a row without a project key, a row with status paused, and an extra project_name column
- when: delivery leadership uploads it
- then: 422 validation lists each problem row by project key (row number when the key is missing) with a reason, and the previous list stays in force

### TCS-46 — CTR-02 negative

- covers: ACT-13, TSK-W4-01
- given: a CSV with the same project key twice, a CSV with a wrong header, and a file that is not UTF-8 CSV
- when: delivery leadership uploads each
- then: each gets 422 with nothing saved; the duplicate is listed under its key with reason duplicate project_key and the others as one entry for row 1

### TCS-47 — CTR-02 negative

- covers: ACT-13, TSK-W4-01
- given: an ordinary employee, a file over 1 MiB, and a file of 5,001 rows
- when: the employee uploads a valid list, then delivery leadership uploads each oversize file
- then: the employee gets 403 and each oversize file gets 413 too_large, and none changes the list

### TCS-48 — CTR-02 negative

- covers: ACT-13
- given: a product owner (not delivery leadership or app administrator)
- when: they upload a valid list
- then: 403 forbidden and the list is unchanged

### TCS-49 — BEH-13 happy

- covers: ACT-13, TSK-W4-01
- given: an app administrator and a valid CSV
- when: they upload it
- then: the list is replaced and its as_of is added to history, same as for delivery leadership

### TCS-50 — BEH-08 negative

- covers: ACT-15, TSK-W2-01
- given: a directory that has never been synced (no last success recorded), an unreadable directory source and a log capture
- when: the directory sync runs
- then: it exits non-zero, logs an ERROR line sync.stale, and records no last success time

### TCS-51 — BEH-05 negative

- covers: ACT-18, TSK-W2-02, TSK-W3-02, TSK-W3-03
- given: a person who left PRJ-1042 in the directory but is still listed as a member in a copy last synced 25 hours ago, and a draft of PRJ-1042
- when: they save PRJ-1042, open PRJ-1042, and open the draft
- then: the save is refused with 403 forbidden and the body holds no client name or full summary; the open has no client_name or full_summary key and meta.editable false, with meta.notice full_details_unavailable; the draft returns 404 not_found; after a successful sync the same person (no longer a member) is still refused

### TCS-52 — BEH-02 negative

- covers: ACT-19, TSK-W1-03, TSK-W3-03
- given: a signed-in pre-sales viewer and a log capture covering the server's access log, error log and usage log
- when: they search with text "Acme Bank" and then trigger a 504 timeout search with the same text
- then: no log record from either request contains "Acme Bank", and no usage event holds it

### TCS-53 — BEH-12 happy

- covers: ACT-12, TSK-W3-03, TSK-W2-03
- given: a pre-sales viewer and an uncleared employee, and records that the pre-sales viewer is cleared for
- when: each searches with a filter that matches those records
- then: the pre-sales viewer's search event has tier full and the employee's has tier anonymised; neither event enters the weekly series as an open

### TCS-54 — BEH-05 happy

- covers: ACT-03, ACT-07, TSK-W3-02, TSK-W3-03
- given: a member of PRJ-1042 with a complete record at version 3
- when: they read PRJ-1042 and then save it with the version read
- then: the read returns project_key, status_state complete, version 3 and the full fields; the save returns 200 with a record at version 4 and meta.editable true; a reader who is not cleared sees neither status_state nor version

## coverage

Every acceptance item ACT-01 to ACT-19 is covered by at least one case. Every task is covered except TSK-W1-01 and TSK-W4-03, declared below.

- TSK-W1-01: Project setup has no boundary behaviour; it is proven by the whole suite being collected and run with one command, and its settings defaults are observed through the 24 hour, 10 second, alert interval and 400 day cases
- TSK-W4-03: The run guide is read by inspection, and the live PostgreSQL check is skipped without a PostgreSQL instance and so cannot be proved by the unit and acceptance suite; the same behaviours are covered above on the test store

## manifest

```json
{
  "spec": "docs/spec/project-portfolio/spec.md",
  "round": 3,
  "read": [
    "docs/spec/project-portfolio/spec.md",
    "docs/spec/project-portfolio/manifest.yaml"
  ],
  "cases": [
    {
      "id": "TCS-01",
      "covers": [
        "ACT-01",
        "TSK-W3-03"
      ],
      "boundary": "BEH-01",
      "path": "happy",
      "given": "a pre-sales viewer with a valid token, and complete records for banking/payments (client Acme Bank) and healthcare/claims",
      "when": "they search with text \"banking\" and filter domain \"payments\"",
      "then": "only the banking/payments record is listed with industry, domain, stack, period, status and anonymised summary, plus its client name and full summary because the viewer is cleared; the response carries meta.notice null"
    },
    {
      "id": "TCS-02",
      "covers": [
        "ACT-01"
      ],
      "boundary": "BEH-01",
      "path": "negative",
      "given": "any signed-in viewer and records that do not match the filters",
      "when": "they search text \"zzz-nothing\" with status \"closed\"",
      "then": "the response is a success with an empty list and no error, so the web client can show its empty-result state"
    },
    {
      "id": "TCS-03",
      "covers": [
        "ACT-01",
        "TSK-W3-03"
      ],
      "boundary": "BEH-01",
      "path": "happy",
      "given": "a signed-in viewer and complete records with different stacks and periods (one 2024-01 to 2024-06, one 2025-03 to ongoing)",
      "when": "they search with filter stack set to one record's stack, then with period_from 2025-01-01 and period_to 2025-12-31",
      "then": "the stack filter lists only records with that stack; the period filter lists the record whose period overlaps the range, including the ongoing one, and not the record that ended in 2024"
    },
    {
      "id": "TCS-04",
      "covers": [
        "ACT-01",
        "TSK-W3-01"
      ],
      "boundary": "BEH-01",
      "path": "negative",
      "given": "a signed-in viewer, one complete record and one draft record that both match the filters",
      "when": "they search with those filters",
      "then": "only the complete record is listed; the draft is not"
    },
    {
      "id": "TCS-05",
      "covers": [
        "ACT-02",
        "TSK-W3-01"
      ],
      "boundary": "BEH-02",
      "path": "negative",
      "given": "an uncleared employee, and a record whose client name \"Acme Bank\" appears in no anonymised field",
      "when": "they search text \"Acme Bank\", and then text found only in the full summary",
      "then": "both searches return an empty list"
    },
    {
      "id": "TCS-06",
      "covers": [
        "ACT-02",
        "TSK-W3-01"
      ],
      "boundary": "BEH-02",
      "path": "happy",
      "given": "the same record, a pre-sales viewer, and a member of a different project",
      "when": "each searches \"Acme Bank\"",
      "then": "the pre-sales viewer gets the record; the member of the other project gets an empty list (clearance is per project); a member of the record's own project also gets it"
    },
    {
      "id": "TCS-07",
      "covers": [
        "ACT-03",
        "TSK-W3-03"
      ],
      "boundary": "BEH-03",
      "path": "happy",
      "given": "a member of project PRJ-1042 whose record is complete",
      "when": "they open PRJ-1042",
      "then": "the record body has the anonymised fields and also client_name and full_summary, and meta.editable is true"
    },
    {
      "id": "TCS-08",
      "covers": [
        "ACT-04",
        "TSK-W3-01"
      ],
      "boundary": "BEH-04",
      "path": "negative",
      "given": "an uncleared employee holding a shared direct link to PRJ-1042",
      "when": "they open PRJ-1042",
      "then": "the response succeeds with the anonymised fields only; the keys client_name and full_summary are absent from the body, not null; meta.editable is false"
    },
    {
      "id": "TCS-09",
      "covers": [
        "ACT-04",
        "TSK-W1-03"
      ],
      "boundary": "BEH-04",
      "path": "negative",
      "given": "an uncleared employee, and a store that is unavailable",
      "when": "they open PRJ-1042 while the store is down",
      "then": "503 with code unavailable and retryable true, with no client name, no full summary and no partial record in the body"
    },
    {
      "id": "TCS-10",
      "covers": [
        "ACT-04"
      ],
      "boundary": "BEH-04",
      "path": "negative",
      "given": "an uncleared employee",
      "when": "they open a project key that does not exist",
      "then": "404 with code not_found and retryable false, and no client name or full summary anywhere in the body"
    },
    {
      "id": "TCS-11",
      "covers": [
        "ACT-05",
        "TSK-W3-02"
      ],
      "boundary": "BEH-05",
      "path": "happy",
      "given": "a member of PRJ-1042 who supplies only some required fields",
      "when": "they save PRJ-1042 at version 0 with a request id",
      "then": "200 with the record as a draft (status_state draft), meta.incomplete true and meta.editable true; the member sees it when they read it, and it is not in the search results of an uncleared employee"
    },
    {
      "id": "TCS-12",
      "covers": [
        "ACT-05",
        "TSK-W3-02"
      ],
      "boundary": "BEH-05",
      "path": "happy",
      "given": "delivery leadership and a member of PRJ-1042, each with a complete body",
      "when": "each saves a record (leadership for a key they are not a member of)",
      "then": "both saves return 200 with the complete FullRecord and meta.incomplete false"
    },
    {
      "id": "TCS-13",
      "covers": [
        "ACT-05"
      ],
      "boundary": "BEH-05",
      "path": "negative",
      "given": "an employee who is not delivery leadership and not a member of PRJ-1042",
      "when": "they try to save PRJ-1042 and then read it",
      "then": "the save is refused with 403 forbidden and nothing is stored; the read shows meta.editable false"
    },
    {
      "id": "TCS-14",
      "covers": [
        "ACT-14",
        "TSK-W3-01"
      ],
      "boundary": "BEH-05",
      "path": "negative",
      "given": "a draft record, and a non-maintainer of it",
      "when": "the non-maintainer searches for it and opens it",
      "then": "it is not listed in the search, and the open returns not found rather than the draft"
    },
    {
      "id": "TCS-15",
      "covers": [
        "ACT-14",
        "TSK-W4-02"
      ],
      "boundary": "BEH-05",
      "path": "negative",
      "given": "a loaded reference list of 10 rows whose keys include one draft record's key and 3 complete records",
      "when": "the product owner opens the adoption report",
      "then": "coverage counts only the complete records: 30%, not 40%"
    },
    {
      "id": "TCS-16",
      "covers": [
        "ACT-06"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "a record with client name \"Acme Bank\"",
      "when": "a maintainer saves it with anonymised summary \"Built for ACME bank\"",
      "then": "422 validation with fields naming anonymised_summary, and the stored record is unchanged"
    },
    {
      "id": "TCS-17",
      "covers": [
        "ACT-06"
      ],
      "boundary": "BEH-06",
      "path": "happy",
      "given": "a maintainer and a summary containing markup characters such as <b>hi</b> and no client name",
      "when": "they save and then read the record",
      "then": "the save succeeds and the read returns the text exactly as given inside the JSON, with no markup built by the API"
    },
    {
      "id": "TCS-18",
      "covers": [
        "ACT-07",
        "TSK-W1-02"
      ],
      "boundary": "BEH-07",
      "path": "negative",
      "given": "two maintainers both holding PRJ-1042 at version 3, the first has saved a change",
      "when": "the second saves with version 3 and a new request id",
      "then": "409 record_changed and the stored record keeps the first change"
    },
    {
      "id": "TCS-19",
      "covers": [
        "ACT-07",
        "TSK-W1-02"
      ],
      "boundary": "BEH-07",
      "path": "happy",
      "given": "a save with request id R sent once at version 3, then sent again with the same request id R",
      "when": "the second request arrives",
      "then": "it returns the first result, the record still has one row at the version the first save produced, and the version was incremented once"
    },
    {
      "id": "TCS-20",
      "covers": [
        "ACT-07"
      ],
      "boundary": "BEH-07",
      "path": "happy",
      "given": "a record at version 3",
      "when": "a maintainer saves with version 3 and a new request id",
      "then": "200 and the record is now at version 4"
    },
    {
      "id": "TCS-21",
      "covers": [
        "ACT-08",
        "TSK-W2-01"
      ],
      "boundary": "BEH-08",
      "path": "happy",
      "given": "an engineer not a member of PRJ-1042 who sees it anonymised, then added to PRJ-1042 in the directory source",
      "when": "the directory sync runs and they open PRJ-1042, then they are removed from the source, the sync runs again and they open it",
      "then": "first they see the full record, then only the anonymised record"
    },
    {
      "id": "TCS-22",
      "covers": [
        "ACT-15",
        "TSK-W2-02"
      ],
      "boundary": "BEH-08",
      "path": "negative",
      "given": "the last successful sync recorded 25 hours ago, a pre-sales viewer, and a log capture",
      "when": "they search for text found only in a client name",
      "then": "anonymised results with that record absent, meta.notice full_details_unavailable, and one ERROR log line sync.stale written by the search itself without anyone calling the sync status"
    },
    {
      "id": "TCS-23",
      "covers": [
        "ACT-15",
        "TSK-W2-02"
      ],
      "boundary": "BEH-08",
      "path": "negative",
      "given": "the copy stale as above, a log capture and a stub clock",
      "when": "three searches arrive within the alert interval, then one arrives after the interval has passed",
      "then": "the sync.stale line is logged once for the first three and again for the one after the interval"
    },
    {
      "id": "TCS-24",
      "covers": [
        "ACT-15",
        "TSK-W2-02"
      ],
      "boundary": "BEH-08",
      "path": "negative",
      "given": "a directory that has never been synced (no last success recorded) and a pre-sales viewer",
      "when": "they search and open PRJ-1042",
      "then": "they get the anonymised tier, the notice full_details_unavailable is present, and sync status reports stale true"
    },
    {
      "id": "TCS-25",
      "covers": [
        "ACT-15",
        "TSK-W2-01"
      ],
      "boundary": "BEH-08",
      "path": "negative",
      "given": "a copy last synced 25 hours ago, an unreadable directory source and a log capture",
      "when": "the directory sync runs",
      "then": "it exits non-zero, logs an ERROR line sync.stale, and leaves the copy and last success time unchanged; with a copy only 2 hours old the same failure exits non-zero without the sync.stale line"
    },
    {
      "id": "TCS-26",
      "covers": [
        "ACT-15",
        "TSK-W2-02"
      ],
      "boundary": "BEH-08",
      "path": "happy",
      "given": "an app administrator, a recent sync, and an employee",
      "when": "each asks for the sync status",
      "then": "the administrator gets last success time, age in hours and stale false (stale true when 25 hours old, and last success null with age null and stale true when never synced); the employee gets 403"
    },
    {
      "id": "TCS-27",
      "covers": [
        "ACT-09",
        "TSK-W2-02"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "a signed-in person absent from the directory copy, and another whose only role is an unknown name",
      "when": "each searches for text found only in a client name and opens PRJ-1042",
      "then": "both get the anonymised tier, the record is absent from search, and the open has no client_name or full_summary key; neither gets a notice because neither would be cleared"
    },
    {
      "id": "TCS-28",
      "covers": [
        "ACT-09"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "a pre-sales person in the copy, and a directory source that cannot be read at the next sync",
      "when": "the sync fails and, after the copy passes 24 hours, they open PRJ-1042",
      "then": "they get the anonymised record and meta.notice full_details_unavailable"
    },
    {
      "id": "TCS-29",
      "covers": [
        "ACT-08",
        "TSK-W2-01"
      ],
      "boundary": "CTR-01",
      "path": "negative",
      "given": "a stored directory copy, and a directory source that is missing or malformed",
      "when": "the directory sync runs",
      "then": "it exits non-zero, the stored copy and last success time are unchanged, and the failure is recorded with its error and attempt time"
    },
    {
      "id": "TCS-30",
      "covers": [
        "TSK-W2-01",
        "ACT-09"
      ],
      "boundary": "CTR-01",
      "path": "negative",
      "given": "a directory source listing a person with the roles pre_sales and an unknown role, and another with only an unknown role",
      "when": "the sync runs and each searches for text found only in a client name",
      "then": "the unknown role is dropped: the first person is still cleared (pre_sales) and finds the record, the second gets an empty list"
    },
    {
      "id": "TCS-31",
      "covers": [
        "TSK-W2-01"
      ],
      "boundary": "CTR-01",
      "path": "happy",
      "given": "a stored copy with person A, and a new snapshot without A and with person B",
      "when": "the sync runs",
      "then": "B is present and A is gone from what the API treats as the directory, so A is anonymised on the next request"
    },
    {
      "id": "TCS-32",
      "covers": [
        "ACT-10",
        "TSK-W1-03"
      ],
      "boundary": "BEH-10",
      "path": "negative",
      "given": "no token, a token with a bad signature, and an expired token",
      "when": "each calls search and a project read",
      "then": "each gets 401 unauthenticated with retryable false and no project content"
    },
    {
      "id": "TCS-33",
      "covers": [
        "TSK-W1-03"
      ],
      "boundary": "BEH-10",
      "path": "happy",
      "given": "no token, and a token minted by the token command for a seeded identity",
      "when": "a call to the health probe, then a search with the minted token",
      "then": "the health probe succeeds without a token and the search succeeds with the minted token"
    },
    {
      "id": "TCS-34",
      "covers": [
        "TSK-W1-03"
      ],
      "boundary": "BEH-10",
      "path": "negative",
      "given": "a handler that takes longer than the 10 second limit",
      "when": "a signed-in viewer searches",
      "then": "504 timeout with retryable true and no list, and every error body has code, message and retryable"
    },
    {
      "id": "TCS-35",
      "covers": [
        "ACT-11",
        "TSK-W4-02"
      ],
      "boundary": "BEH-11",
      "path": "happy",
      "given": "a loaded reference list of 10 rows as of 2026-12-01 (earlier list as of 2026-06-01) and 4 complete records whose keys are in it",
      "when": "the product owner opens the adoption report",
      "then": "coverage is 40.0 (percent) with as-of 2026-12-01 and the earlier as-of 2026-06-01, and each weekly entry has the week, presales_full_open and complete"
    },
    {
      "id": "TCS-36",
      "covers": [
        "ACT-11"
      ],
      "boundary": "BEH-11",
      "path": "negative",
      "given": "no list loaded, and an ordinary employee",
      "when": "the product owner opens the report, and the employee tries to",
      "then": "the report shows coverage unknown with no percentage, and the employee gets 403"
    },
    {
      "id": "TCS-37",
      "covers": [
        "ACT-12",
        "TSK-W2-03",
        "TSK-W3-03"
      ],
      "boundary": "BEH-12",
      "path": "happy",
      "given": "a pre-sales viewer, records for industry banking, and usage events read back",
      "when": "they search with filter industry banking and text \"Acme\", and open PRJ-1042",
      "then": "two events are stored (search, open) with role pre_sales, event type, filters {industry: banking}, project key on the open, tier full on the open and a time, with no user identifier and no search text; the search event's tier is full because the result held a full record"
    },
    {
      "id": "TCS-38",
      "covers": [
        "ACT-12",
        "TSK-W2-03"
      ],
      "boundary": "BEH-12",
      "path": "negative",
      "given": "a viewer with roles delivery_leadership and product_owner, and one with no role",
      "when": "each searches",
      "then": "the stored roles are delivery_leadership (first in the fixed order) and none"
    },
    {
      "id": "TCS-39",
      "covers": [
        "ACT-12",
        "TSK-W3-03",
        "TSK-W2-03"
      ],
      "boundary": "BEH-12",
      "path": "negative",
      "given": "a signed-in viewer and records that hold industry banking",
      "when": "they search with industry \"Acme Bank\" and a period bound",
      "then": "the search succeeds with an empty list, the event stores the industry value as other and keeps the period bound"
    },
    {
      "id": "TCS-40",
      "covers": [
        "ACT-12",
        "TSK-W2-03"
      ],
      "boundary": "BEH-12",
      "path": "negative",
      "given": "a usage store that fails on write",
      "when": "a viewer searches",
      "then": "the search still succeeds, the failure is logged, and the week is reported with complete false"
    },
    {
      "id": "TCS-41",
      "covers": [
        "ACT-12",
        "TSK-W4-02"
      ],
      "boundary": "BEH-12",
      "path": "happy",
      "given": "a pre-sales viewer who opened full records three times in week 5 and none in week 6, and a week with a failed usage write",
      "when": "the product owner reads the weekly series",
      "then": "week 5 shows presales_full_open true once, week 6 shows false (zero as false), the failed week shows complete false, and 13 weeks are returned unless a weeks value is given"
    },
    {
      "id": "TCS-42",
      "covers": [
        "ACT-17",
        "TSK-W4-02",
        "TSK-W2-03"
      ],
      "boundary": "BEH-12",
      "path": "negative",
      "given": "a pre-sales viewer who opens PRJ-1042 in week 5 while the sync is 25 hours old and again in week 6 after a sync",
      "when": "the product owner reads the weekly series",
      "then": "week 5 shows presales_full_open false because that open was served anonymised (stored tier anonymised), and week 6 shows true"
    },
    {
      "id": "TCS-43",
      "covers": [
        "ACT-16",
        "TSK-W2-03",
        "TSK-W1-02"
      ],
      "boundary": "BEH-12",
      "path": "happy",
      "given": "usage events, failed-write counts and idempotency save records 401 and 399 days old",
      "when": "the retention purge command runs",
      "then": "the 401-day usage events, failed-write counts and save records are deleted and the 399-day ones remain"
    },
    {
      "id": "TCS-44",
      "covers": [
        "ACT-13",
        "TSK-W4-01"
      ],
      "boundary": "CTR-02",
      "path": "happy",
      "given": "delivery leadership and a valid CSV with header project_key,status and as_of 2026-12-01, with a previous list loaded",
      "when": "they upload it",
      "then": "200 with as_of, the row count and history_as_of listing the earlier dates; the new list replaces the old one rather than adding to it"
    },
    {
      "id": "TCS-45",
      "covers": [
        "ACT-13",
        "TSK-W4-01"
      ],
      "boundary": "CTR-02",
      "path": "negative",
      "given": "a CSV with a row without a project key, a row with status paused, and an extra project_name column",
      "when": "delivery leadership uploads it",
      "then": "422 validation lists each problem row by project key (row number when the key is missing) with a reason, and the previous list stays in force"
    },
    {
      "id": "TCS-46",
      "covers": [
        "ACT-13",
        "TSK-W4-01"
      ],
      "boundary": "CTR-02",
      "path": "negative",
      "given": "a CSV with the same project key twice, a CSV with a wrong header, and a file that is not UTF-8 CSV",
      "when": "delivery leadership uploads each",
      "then": "each gets 422 with nothing saved; the duplicate is listed under its key with reason duplicate project_key and the others as one entry for row 1"
    },
    {
      "id": "TCS-47",
      "covers": [
        "ACT-13",
        "TSK-W4-01"
      ],
      "boundary": "CTR-02",
      "path": "negative",
      "given": "an ordinary employee, a file over 1 MiB, and a file of 5,001 rows",
      "when": "the employee uploads a valid list, then delivery leadership uploads each oversize file",
      "then": "the employee gets 403 and each oversize file gets 413 too_large, and none changes the list"
    },
    {
      "id": "TCS-48",
      "covers": [
        "ACT-13"
      ],
      "boundary": "CTR-02",
      "path": "negative",
      "given": "a product owner (not delivery leadership or app administrator)",
      "when": "they upload a valid list",
      "then": "403 forbidden and the list is unchanged"
    },
    {
      "id": "TCS-49",
      "covers": [
        "ACT-13",
        "TSK-W4-01"
      ],
      "boundary": "BEH-13",
      "path": "happy",
      "given": "an app administrator and a valid CSV",
      "when": "they upload it",
      "then": "the list is replaced and its as_of is added to history, same as for delivery leadership"
    },
    {
      "id": "TCS-50",
      "covers": [
        "ACT-15",
        "TSK-W2-01"
      ],
      "boundary": "BEH-08",
      "path": "negative",
      "given": "a directory that has never been synced (no last success recorded), an unreadable directory source and a log capture",
      "when": "the directory sync runs",
      "then": "it exits non-zero, logs an ERROR line sync.stale, and records no last success time"
    },
    {
      "id": "TCS-51",
      "covers": [
        "ACT-18",
        "TSK-W2-02",
        "TSK-W3-02",
        "TSK-W3-03"
      ],
      "boundary": "BEH-05",
      "path": "negative",
      "given": "a person who left PRJ-1042 in the directory but is still listed as a member in a copy last synced 25 hours ago, and a draft of PRJ-1042",
      "when": "they save PRJ-1042, open PRJ-1042, and open the draft",
      "then": "the save is refused with 403 forbidden and the body holds no client name or full summary; the open has no client_name or full_summary key and meta.editable false, with meta.notice full_details_unavailable; the draft returns 404 not_found; after a successful sync the same person (no longer a member) is still refused"
    },
    {
      "id": "TCS-52",
      "covers": [
        "ACT-19",
        "TSK-W1-03",
        "TSK-W3-03"
      ],
      "boundary": "BEH-02",
      "path": "negative",
      "given": "a signed-in pre-sales viewer and a log capture covering the server's access log, error log and usage log",
      "when": "they search with text \"Acme Bank\" and then trigger a 504 timeout search with the same text",
      "then": "no log record from either request contains \"Acme Bank\", and no usage event holds it"
    },
    {
      "id": "TCS-53",
      "covers": [
        "ACT-12",
        "TSK-W3-03",
        "TSK-W2-03"
      ],
      "boundary": "BEH-12",
      "path": "happy",
      "given": "a pre-sales viewer and an uncleared employee, and records that the pre-sales viewer is cleared for",
      "when": "each searches with a filter that matches those records",
      "then": "the pre-sales viewer's search event has tier full and the employee's has tier anonymised; neither event enters the weekly series as an open"
    },
    {
      "id": "TCS-54",
      "covers": [
        "ACT-03",
        "ACT-07",
        "TSK-W3-02",
        "TSK-W3-03"
      ],
      "boundary": "BEH-05",
      "path": "happy",
      "given": "a member of PRJ-1042 with a complete record at version 3",
      "when": "they read PRJ-1042 and then save it with the version read",
      "then": "the read returns project_key, status_state complete, version 3 and the full fields; the save returns 200 with a record at version 4 and meta.editable true; a reader who is not cleared sees neither status_state nor version"
    }
  ],
  "not_covered": [
    {
      "id": "TSK-W1-01",
      "why": "Project setup has no boundary behaviour; its settings defaults are observed through the 24 hour, 10 second, alert interval and 400 day cases"
    },
    {
      "id": "TSK-W4-03",
      "why": "The README is read by inspection and the live PostgreSQL check needs a PostgreSQL instance, so it is skipped in the unit and acceptance suite; the same behaviours are covered on the test store"
    }
  ],
  "handoff": {
    "stage": "write-tests",
    "outcome": "pass",
    "next": "review-spec"
  }
}
```
