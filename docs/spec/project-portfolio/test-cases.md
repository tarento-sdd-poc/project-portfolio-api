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

Written for the software engineer who turns each case into an executable test, and the reviewer who checks it. Every case is observed at the HTTP surface, the directory sync run, the reference-list upload or the retention command, in the spec's terms.

## cases

### TCS-01 — BEH-01 happy

- covers: ACT-01, TSK-W3-03
- given: a pre-sales viewer with a valid token, and complete records for banking/payments (client Acme Bank) and healthcare/claims
- when: they search with text "banking" and filter domain "payments"
- then: only the banking/payments record is listed, with industry, domain, stack, period, status and anonymised summary, plus its client name and full summary because the viewer is cleared

### TCS-02 — BEH-01 negative

- covers: ACT-01
- given: any signed-in viewer and records that do not match the filters
- when: they search text "zzz-nothing" with status "closed"
- then: the response is success with an empty list and no error, so the web client can show its empty-result state

### TCS-03 — BEH-02 negative

- covers: ACT-02, TSK-W3-01
- given: an uncleared employee, and a record whose client name "Acme Bank" appears in no anonymised field
- when: they search text "Acme Bank"
- then: the record is not returned, and a search for text found only in the full summary also returns nothing

### TCS-04 — BEH-02 happy

- covers: ACT-02
- given: the same record, a pre-sales viewer, and a project member of a different project
- when: each searches "Acme Bank"
- then: the pre-sales viewer gets the record; the member of the other project does not (clearance is per project)

### TCS-05 — BEH-03 happy

- covers: ACT-03, TSK-W3-03
- given: a member of project PRJ-1042 whose record is complete
- when: they open PRJ-1042
- then: the body has the anonymised fields and also client_name and full_summary

### TCS-06 — BEH-04 negative

- covers: ACT-04, TSK-W3-01
- given: an uncleared employee holding a shared direct link to PRJ-1042
- when: they open PRJ-1042
- then: the response succeeds with the anonymised fields only; the keys client_name and full_summary are absent from the body, not null

### TCS-07 — BEH-04 negative

- covers: ACT-04
- given: an uncleared employee and a store that is unavailable, then a missing project key
- when: they open PRJ-1042 while the store is down, then open a key that does not exist
- then: the 503 and 404 error bodies contain no client name or full summary, and no partial record

### TCS-08 — BEH-05 happy

- covers: ACT-05, TSK-W3-02
- given: a member of PRJ-1042 who has filled only some required fields
- when: they save the record for PRJ-1042 at version 0
- then: the save succeeds, the record is a draft marked incomplete, and the member sees it with the edit flag set

### TCS-09 — BEH-05 negative

- covers: ACT-05
- given: an employee who is not delivery leadership and not a member of PRJ-1042
- when: they try to save PRJ-1042 and then read it
- then: the save is refused with 403 forbidden, and the read shows the edit flag false

### TCS-10 — BEH-05 negative

- covers: ACT-14, TSK-W3-01
- given: a draft record, a non-maintainer, and the adoption report
- when: the non-maintainer searches and opens it, and the report is requested
- then: the draft is not listed and not returned to them, and it is not counted as a complete record in coverage

### TCS-11 — BEH-06 negative

- covers: ACT-06
- given: a record with client name "Acme Bank"
- when: a maintainer saves it with anonymised summary "Built for ACME bank"
- then: 422 validation with the field anonymised_summary named, and the stored record is unchanged

### TCS-12 — BEH-07 negative

- covers: ACT-07, TSK-W1-02
- given: two maintainers both holding PRJ-1042 at version 3, the first has saved a change
- when: the second saves at version 3
- then: 409 record_changed and the stored record keeps the first change

### TCS-13 — BEH-07 happy

- covers: ACT-07
- given: a save with request_id R sent once and then again with the same request_id
- when: the second request arrives
- then: it returns the first result and the record still has one row at the version the first save produced

### TCS-14 — BEH-08 happy

- covers: ACT-08, TSK-W2-01
- given: an engineer who is not a member of PRJ-1042 and sees it anonymised, then added to PRJ-1042 in the directory fixture
- when: the directory sync runs and they open PRJ-1042, then they are removed from the fixture, the sync runs again and they open it
- then: first they see the full record, then only the anonymised record

### TCS-15 — BEH-08 negative

- covers: ACT-15, TSK-W2-02
- given: the last successful sync recorded 25 hours ago and a pre-sales viewer
- when: they search for text found only in a client name
- then: they get anonymised results only with notice full_details_unavailable, and the sync status shows stale true

### TCS-16 — BEH-08 happy

- covers: ACT-15, TSK-W2-02
- given: an app administrator, a recent sync, and an employee
- when: each asks for the sync status
- then: the administrator gets the last success time, its age in hours and stale false; the employee gets 403

### TCS-17 — BEH-09 negative

- covers: ACT-09, TSK-W2-02
- given: a signed-in person absent from the directory copy, and another whose only role is an unknown name
- when: each searches and opens PRJ-1042
- then: both get the anonymised tier and no client name or full summary

### TCS-18 — BEH-09 negative

- covers: ACT-09
- given: a pre-sales person in the copy, and a directory source that cannot be read at the next sync
- when: the sync fails and, after the copy passes 24 hours, they open PRJ-1042
- then: they get the anonymised record and the notice full_details_unavailable

### TCS-19 — CTR-01 negative

- covers: ACT-08, TSK-W2-01
- given: a stored directory copy, and a directory source that is missing or malformed
- when: the directory sync runs
- then: it exits non-zero, the stored copy and last success time are unchanged, and the failure is recorded

### TCS-20 — CTR-01 negative

- covers: TSK-W2-01
- given: a directory source listing a role name that is not pre_sales, delivery_leadership, product_owner or app_admin
- when: the sync runs and that person searches for a hidden field
- then: the unknown role is dropped, so the person is treated as having no role

### TCS-21 — BEH-10 negative

- covers: ACT-10, TSK-W1-03
- given: no token, a token with a bad signature, and an expired token
- when: each calls search and a project read
- then: each gets 401 unauthenticated with retryable false and no project content

### TCS-22 — BEH-10 negative

- covers: TSK-W1-03
- given: a handler that takes longer than the 10 second limit
- when: a signed-in viewer searches
- then: 504 timeout with retryable true and no list, and every error body has code, message and retryable

### TCS-23 — BEH-11 happy

- covers: ACT-11, TSK-W4-02
- given: a loaded reference list of 10 rows as of 2026-12-01 (earlier list as of 2026-06-01) and 4 complete records whose keys are in it
- when: the product owner opens the adoption report
- then: coverage is 40% with as-of 2026-12-01 and the earlier as-of 2026-06-01

### TCS-24 — BEH-11 negative

- covers: ACT-11
- given: no list loaded, and an ordinary employee
- when: the product owner opens the report, and the employee tries to
- then: the report shows coverage unknown with no percentage, and the employee gets 403

### TCS-25 — BEH-12 happy

- covers: ACT-12, TSK-W2-03, TSK-W3-03
- given: a pre-sales viewer
- when: they search with filters industry banking and text "Acme", and open PRJ-1042
- then: the usage events hold role, event type, filters and project key and time, with no user identifier and no search text

### TCS-26 — BEH-12 negative

- covers: ACT-12, TSK-W2-03
- given: a usage store that fails on write
- when: a viewer searches
- then: the search still succeeds, the week is reported with complete false, and the failure is counted

### TCS-27 — BEH-12 happy

- covers: ACT-12, TSK-W4-02
- given: a pre-sales viewer who opened full records three times in week 5 and none in week 6
- when: the product owner reads the weekly series
- then: week 5 shows true once, week 6 shows false (zero as zero)

### TCS-28 — BEH-12 happy

- covers: ACT-16, TSK-W2-03
- given: usage events 401 and 399 days old
- when: the retention purge command runs
- then: the 401-day events are deleted and the 399-day events remain

### TCS-29 — CTR-02 happy

- covers: ACT-13, TSK-W4-01
- given: delivery leadership and a valid CSV with header project_key,status and as-of 2026-12-01, with a previous list loaded
- when: they upload it
- then: the new list replaces the old one and the response lists the new as-of with the earlier as-of dates

### TCS-30 — CTR-02 negative

- covers: ACT-13
- given: a CSV with a row without a project key, a row with status paused, and an extra project_name column
- when: delivery leadership uploads it
- then: 422 lists each problem row by project key or row number with a reason, and the previous list stays in force

### TCS-31 — CTR-02 negative

- covers: ACT-13
- given: an ordinary employee, and a file over the size limit
- when: each uploads a list
- then: the employee gets 403 and the oversize file gets 413, and neither changes the list

## coverage

Every acceptance item ACT-01 to ACT-16 is covered by at least one case. Every task is covered except TSK-W1-01 and TSK-W4-03, declared below.

- TSK-W1-01: Project setup has no boundary behaviour; it is proven by the whole suite being collected and run with one command, and its settings defaults are observed through the 24 hour, 10 second and 400 day cases
- TSK-W4-03: The run guide is read by inspection, and the PostgreSQL check needs a PostgreSQL instance that the unit and acceptance suite does not provide; the same behaviours are covered above on the test store

## manifest

```json
{
  "spec": "docs/spec/project-portfolio/spec.md",
  "round": 1,
  "read": [
    "docs/spec/project-portfolio/spec.md",
    "docs/spec/project-portfolio/manifest.yaml",
    "docs/grounding/project-portfolio/report.md",
    "docs/grounding/project-portfolio/prd.md"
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
      "then": "only the banking/payments record is listed, with industry, domain, stack, period, status and anonymised summary, plus its client name and full summary because the viewer is cleared"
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
      "then": "the response is success with an empty list and no error, so the web client can show its empty-result state"
    },
    {
      "id": "TCS-03",
      "covers": [
        "ACT-02",
        "TSK-W3-01"
      ],
      "boundary": "BEH-02",
      "path": "negative",
      "given": "an uncleared employee, and a record whose client name \"Acme Bank\" appears in no anonymised field",
      "when": "they search text \"Acme Bank\"",
      "then": "the record is not returned, and a search for text found only in the full summary also returns nothing"
    },
    {
      "id": "TCS-04",
      "covers": [
        "ACT-02"
      ],
      "boundary": "BEH-02",
      "path": "happy",
      "given": "the same record, a pre-sales viewer, and a project member of a different project",
      "when": "each searches \"Acme Bank\"",
      "then": "the pre-sales viewer gets the record; the member of the other project does not (clearance is per project)"
    },
    {
      "id": "TCS-05",
      "covers": [
        "ACT-03",
        "TSK-W3-03"
      ],
      "boundary": "BEH-03",
      "path": "happy",
      "given": "a member of project PRJ-1042 whose record is complete",
      "when": "they open PRJ-1042",
      "then": "the body has the anonymised fields and also client_name and full_summary"
    },
    {
      "id": "TCS-06",
      "covers": [
        "ACT-04",
        "TSK-W3-01"
      ],
      "boundary": "BEH-04",
      "path": "negative",
      "given": "an uncleared employee holding a shared direct link to PRJ-1042",
      "when": "they open PRJ-1042",
      "then": "the response succeeds with the anonymised fields only; the keys client_name and full_summary are absent from the body, not null"
    },
    {
      "id": "TCS-07",
      "covers": [
        "ACT-04"
      ],
      "boundary": "BEH-04",
      "path": "negative",
      "given": "an uncleared employee and a store that is unavailable, then a missing project key",
      "when": "they open PRJ-1042 while the store is down, then open a key that does not exist",
      "then": "the 503 and 404 error bodies contain no client name or full summary, and no partial record"
    },
    {
      "id": "TCS-08",
      "covers": [
        "ACT-05",
        "TSK-W3-02"
      ],
      "boundary": "BEH-05",
      "path": "happy",
      "given": "a member of PRJ-1042 who has filled only some required fields",
      "when": "they save the record for PRJ-1042 at version 0",
      "then": "the save succeeds, the record is a draft marked incomplete, and the member sees it with the edit flag set"
    },
    {
      "id": "TCS-09",
      "covers": [
        "ACT-05"
      ],
      "boundary": "BEH-05",
      "path": "negative",
      "given": "an employee who is not delivery leadership and not a member of PRJ-1042",
      "when": "they try to save PRJ-1042 and then read it",
      "then": "the save is refused with 403 forbidden, and the read shows the edit flag false"
    },
    {
      "id": "TCS-10",
      "covers": [
        "ACT-14",
        "TSK-W3-01"
      ],
      "boundary": "BEH-05",
      "path": "negative",
      "given": "a draft record, a non-maintainer, and the adoption report",
      "when": "the non-maintainer searches and opens it, and the report is requested",
      "then": "the draft is not listed and not returned to them, and it is not counted as a complete record in coverage"
    },
    {
      "id": "TCS-11",
      "covers": [
        "ACT-06"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "a record with client name \"Acme Bank\"",
      "when": "a maintainer saves it with anonymised summary \"Built for ACME bank\"",
      "then": "422 validation with the field anonymised_summary named, and the stored record is unchanged"
    },
    {
      "id": "TCS-12",
      "covers": [
        "ACT-07",
        "TSK-W1-02"
      ],
      "boundary": "BEH-07",
      "path": "negative",
      "given": "two maintainers both holding PRJ-1042 at version 3, the first has saved a change",
      "when": "the second saves at version 3",
      "then": "409 record_changed and the stored record keeps the first change"
    },
    {
      "id": "TCS-13",
      "covers": [
        "ACT-07"
      ],
      "boundary": "BEH-07",
      "path": "happy",
      "given": "a save with request_id R sent once and then again with the same request_id",
      "when": "the second request arrives",
      "then": "it returns the first result and the record still has one row at the version the first save produced"
    },
    {
      "id": "TCS-14",
      "covers": [
        "ACT-08",
        "TSK-W2-01"
      ],
      "boundary": "BEH-08",
      "path": "happy",
      "given": "an engineer who is not a member of PRJ-1042 and sees it anonymised, then added to PRJ-1042 in the directory fixture",
      "when": "the directory sync runs and they open PRJ-1042, then they are removed from the fixture, the sync runs again and they open it",
      "then": "first they see the full record, then only the anonymised record"
    },
    {
      "id": "TCS-15",
      "covers": [
        "ACT-15",
        "TSK-W2-02"
      ],
      "boundary": "BEH-08",
      "path": "negative",
      "given": "the last successful sync recorded 25 hours ago and a pre-sales viewer",
      "when": "they search for text found only in a client name",
      "then": "they get anonymised results only with notice full_details_unavailable, and the sync status shows stale true"
    },
    {
      "id": "TCS-16",
      "covers": [
        "ACT-15",
        "TSK-W2-02"
      ],
      "boundary": "BEH-08",
      "path": "happy",
      "given": "an app administrator, a recent sync, and an employee",
      "when": "each asks for the sync status",
      "then": "the administrator gets the last success time, its age in hours and stale false; the employee gets 403"
    },
    {
      "id": "TCS-17",
      "covers": [
        "ACT-09",
        "TSK-W2-02"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "a signed-in person absent from the directory copy, and another whose only role is an unknown name",
      "when": "each searches and opens PRJ-1042",
      "then": "both get the anonymised tier and no client name or full summary"
    },
    {
      "id": "TCS-18",
      "covers": [
        "ACT-09"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "a pre-sales person in the copy, and a directory source that cannot be read at the next sync",
      "when": "the sync fails and, after the copy passes 24 hours, they open PRJ-1042",
      "then": "they get the anonymised record and the notice full_details_unavailable"
    },
    {
      "id": "TCS-19",
      "covers": [
        "ACT-08",
        "TSK-W2-01"
      ],
      "boundary": "CTR-01",
      "path": "negative",
      "given": "a stored directory copy, and a directory source that is missing or malformed",
      "when": "the directory sync runs",
      "then": "it exits non-zero, the stored copy and last success time are unchanged, and the failure is recorded"
    },
    {
      "id": "TCS-20",
      "covers": [
        "TSK-W2-01"
      ],
      "boundary": "CTR-01",
      "path": "negative",
      "given": "a directory source listing a role name that is not pre_sales, delivery_leadership, product_owner or app_admin",
      "when": "the sync runs and that person searches for a hidden field",
      "then": "the unknown role is dropped, so the person is treated as having no role"
    },
    {
      "id": "TCS-21",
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
      "id": "TCS-22",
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
      "id": "TCS-23",
      "covers": [
        "ACT-11",
        "TSK-W4-02"
      ],
      "boundary": "BEH-11",
      "path": "happy",
      "given": "a loaded reference list of 10 rows as of 2026-12-01 (earlier list as of 2026-06-01) and 4 complete records whose keys are in it",
      "when": "the product owner opens the adoption report",
      "then": "coverage is 40% with as-of 2026-12-01 and the earlier as-of 2026-06-01"
    },
    {
      "id": "TCS-24",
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
      "id": "TCS-25",
      "covers": [
        "ACT-12",
        "TSK-W2-03",
        "TSK-W3-03"
      ],
      "boundary": "BEH-12",
      "path": "happy",
      "given": "a pre-sales viewer",
      "when": "they search with filters industry banking and text \"Acme\", and open PRJ-1042",
      "then": "the usage events hold role, event type, filters and project key and time, with no user identifier and no search text"
    },
    {
      "id": "TCS-26",
      "covers": [
        "ACT-12",
        "TSK-W2-03"
      ],
      "boundary": "BEH-12",
      "path": "negative",
      "given": "a usage store that fails on write",
      "when": "a viewer searches",
      "then": "the search still succeeds, the week is reported with complete false, and the failure is counted"
    },
    {
      "id": "TCS-27",
      "covers": [
        "ACT-12",
        "TSK-W4-02"
      ],
      "boundary": "BEH-12",
      "path": "happy",
      "given": "a pre-sales viewer who opened full records three times in week 5 and none in week 6",
      "when": "the product owner reads the weekly series",
      "then": "week 5 shows true once, week 6 shows false (zero as zero)"
    },
    {
      "id": "TCS-28",
      "covers": [
        "ACT-16",
        "TSK-W2-03"
      ],
      "boundary": "BEH-12",
      "path": "happy",
      "given": "usage events 401 and 399 days old",
      "when": "the retention purge command runs",
      "then": "the 401-day events are deleted and the 399-day events remain"
    },
    {
      "id": "TCS-29",
      "covers": [
        "ACT-13",
        "TSK-W4-01"
      ],
      "boundary": "CTR-02",
      "path": "happy",
      "given": "delivery leadership and a valid CSV with header project_key,status and as-of 2026-12-01, with a previous list loaded",
      "when": "they upload it",
      "then": "the new list replaces the old one and the response lists the new as-of with the earlier as-of dates"
    },
    {
      "id": "TCS-30",
      "covers": [
        "ACT-13"
      ],
      "boundary": "CTR-02",
      "path": "negative",
      "given": "a CSV with a row without a project key, a row with status paused, and an extra project_name column",
      "when": "delivery leadership uploads it",
      "then": "422 lists each problem row by project key or row number with a reason, and the previous list stays in force"
    },
    {
      "id": "TCS-31",
      "covers": [
        "ACT-13"
      ],
      "boundary": "CTR-02",
      "path": "negative",
      "given": "an ordinary employee, and a file over the size limit",
      "when": "each uploads a list",
      "then": "the employee gets 403 and the oversize file gets 413, and neither changes the list"
    }
  ],
  "not_covered": [
    {
      "id": "TSK-W1-01",
      "why": "Project setup has no boundary behaviour; it is proven by the whole suite being collected and run with one command, and its settings defaults are observed through the 24 hour, 10 second and 400 day cases"
    },
    {
      "id": "TSK-W4-03",
      "why": "The run guide is read by inspection, and the PostgreSQL check needs a PostgreSQL instance that the unit and acceptance suite does not provide; the same behaviours are covered above on the test store"
    }
  ],
  "handoff": {
    "stage": "write-tests",
    "outcome": "pass",
    "next": "review-spec"
  }
}
```
