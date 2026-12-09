---
contract-version: 3
skill: review-spec
skill-version: 3.0.0-rc.7
profile: github
kind: initiative
repo: tarento-sdd-poc/project-portfolio-api
role: tech-lead
lane: spec
model: claude-sonnet-5-5
---

# Spec review — project-portfolio

## summary

Round 3. `spec_lint.py` and `tests_lint.py` both pass, so all ten rows were scored. The round 2 critical finding is fixed: while the directory copy is stale, maintainer rights are withheld together with the cleared tier. BEH-05 and BEH-08 say so, TSK-W2-02 and TSK-W3-02 carry criteria for it, and TCS-51 (ACT-18) tests a leaver still listed in a copy 25 h old on save, open and draft. The other round 2 items are fixed too: search text is kept out of the access log (TSK-W1-03, TCS-52), `save_receipt` and `usage_write_failure` are purged (TCS-43), the record, report and sync-status shapes are in the interfaces section, the search event's `tier` and the `known_values` argument are defined, and TCS-14 now agrees with BEH-05.

No critical row fails, so the next step is the spec pull request. Four rows carry should-fix items for the builder; none blocks the build.

1. **S3.** The `fields` member of the error body has two shapes: BEH-06 and TCS-16 give a list of field names, CTR-02 gives a list of `{key|row, reason}` objects, and the HTTP surface does not define it. `PUT` is silent on an invalid value other than the summary (status outside `active|closed`, end before start), on a missing or bad `as_of`, and on a `version` newer than the stored one. BEH-07 does not say whether the maintainer check runs before the `request_id` lookup, nor whether a receipt is scoped to a project key. Read literally, a replayed `request_id` returns "the first result" (a `FullRecord`) even to a viewer who has since lost maintainer rights or who writes to another key. State that authorisation comes first and that a receipt matches only its own project key.
2. **S6.** The directory copy of a leaver stays after the sync dies "(accepted risk, bounded by the alert)", against the PRD's "removed within 24 h of leaving". The data section says the PM should confirm, but no question or PRD item carries it to the PM.
3. **S8.** TSK-W3-01 builds `schemas.py` (the `AnonymisedRecord` and `FullRecord` fields) but its `spec-sections` are behaviour, data and decisions; the field list and `status_state` and `version` are in interfaces. TSK-W2-02 reads the directory tables but its sections omit data.
4. **S9.** BEH-01 includes a draft in search for a viewer who may edit it; BEH-05 says a draft is "left out of search and the coverage count". TSK-W3-01 follows BEH-01 and TCS-04 and TCS-14 only test non-maintainers, so a maintainer's search has no case either way. The access-log filter lives in TSK-W1-03 (`implements` REQ-13 only), but the REQ-15 and REQ-02 traces do not list that task.

Not scored: BEH-06 compares the summary with the client name, and a draft may have no client name; an empty name is a substring of every summary, so the builder should skip the check then. No case names it.

S1, S2, S4, S5, S7 and S10 pass.

## rows

| Row | Verdict | Severity | Evidence |
|---|---|---|---|
| S1 Traceability is real | PASS | none | BEH-05: "Maintainer status is decided from the directory copy like the tier and is withheld with it while the copy is stale (BEH-08): then `PUT` returns 403 `forbidden` (no hidden field is returned), `meta.editable` is false and no draft is returned." TSK-W2-02 sets `is_maintainer` false while stale, TSK-W3-02 and TSK-W3-03 carry the write and draft criteria, and TCS-51 and ACT-18 test the leaver. Each of the 13 REQs has a behaviour, tasks and at least one case. |
| S2 Grounding holds | PASS | none | Grounding found nothing built; the spec creates everything and modifies only `README.md`. REQ-03, 04, 10 and 16 appear only as the empty list, 503, 504 and error bodies. The added surface (`/health`, `sync-status`, `mint`, `purge`) widens no REQ. |
| S3 Interfaces | FAIL | should-fix | Round 2 items are fixed (record fields, `version` in reads and in the `PUT` response, report and sync-status bodies). New: the error body's `fields` is a list of names in BEH-06 and a list of `{key\|row, reason}` objects in CTR-02, with no definition in the HTTP surface. `PUT` has no rule for an invalid status or period, a missing `request_id`, or a `version` above the stored one; CTR-02 has no rule for a missing or invalid `as_of`; `weeks` has no limits. BEH-07 does not order the maintainer check before the `request_id` lookup or scope a receipt to its project key. |
| S4 Decisions and ADRs | PASS | none | All nine decisions are scored (`covers`). ADR 0002 has two options that satisfy the PRD and differ at run time; ADR 0001 is `superseded` by it. SDC-03 and SDC-04 keep `tdd-only` for a stated reason (the repository and `IdentityVerifier` are the seams); that holds. No decision is `deferred-with-default`. |
| S5 Cases assert behaviour | PASS | none | Every `then` is an HTTP result, an exit code, a log line or a stored event. The new cases would fail without the behaviour: TCS-51 (stale maintainer), TCS-52 (no `q` in any log, including a 504), TCS-43 (purge of three tables), TCS-53 (search-event tier). The maintainer's own search for a draft has no case; that gap comes from the S9 contradiction. |
| S6 Data | FAIL | should-fix | Round 2 items are fixed: `q` is kept out of the access log, and `save_receipt` and `usage_write_failure` are purged (TSK-W2-03, TCS-43). Remaining: the copy of a leaver survives a dead sync "(accepted risk, bounded by the alert)", against the PRD's removal within 24 h (OPQ-02). The spec says the PM should confirm, but nothing routes it to the PM. |
| S7 Waves are buildable | PASS | none | The order holds: W1-02 before W2-01, W2-01 and W1-03 before W2-02, W2-02 before W3-01, W3-01 before W3-02 and W3-03, W4-01 before W4-02, W3-03 and W4-02 before W4-03. Each task has a `python -m pytest` command on the in-memory store, and the live proof names `$POSTGRES_TEST_URL`, which the README task now explains, and requires "no test skipped". |
| S8 Tasks are self-contained | FAIL | should-fix | Round 2 items are fixed (search-event tier; `record_event(session, event, known_values)`). New: TSK-W3-01 creates `schemas.py` but lists `spec-sections` behaviour, data, decisions only; the `AnonymisedRecord` and `FullRecord` fields, `status_state` and `version` are in interfaces, and BEH-03 and the `project` table (`is_complete`) do not give them. TSK-W2-02 reads `directory_person` and `directory_membership` but omits the data section. |
| S9 Manifest honesty | FAIL | should-fix | Round 2 items are fixed (TCS-14 and BEH-05 agree; the never-synced failed sync has TSK-W2-01 and TCS-50). New: BEH-01 says "Draft records are excluded unless the viewer may edit them (BEH-05)" while BEH-05 says a draft is "left out of search and the coverage count", and TSK-W3-01 follows BEH-01. The `traces` for REQ-15 omit TSK-W1-03, which holds the access-log filter that TCS-52 and ACT-19 test; TSK-W1-03 `implements` only REQ-13. |
| S10 Product boundary | PASS | none | Withholding maintainer rights while stale follows PDC-12 (maintainers sit inside the cleared tier) and REQ-11 ("no one is shown the cleared tier"), and adds no state the PRD lacks beyond `meta.editable: false` with the same notice. The retention shortfall is flagged for the PM and not decided by the spec; S6 asks for it to be routed. |

## recommendation

Action: `pass` → the spec pull request. Round 3; no critical row fails. The should-fix items are for the builder and for the author's next touch of the spec:

1. S3: define `fields` once for every 422; say what `PUT` does with an invalid status, period or `version` above the stored one, and what the loader does with a bad `as_of`; say that the maintainer check runs before the `request_id` lookup and that a receipt matches only its own project key.
2. S6: raise the directory-copy retention shortfall with the PM (a question, or a PRD note) so the gate's decider signs knowing it.
3. S8: add `interfaces` to TSK-W3-01 and `data` to TSK-W2-02.
4. S9: choose one rule for a maintainer's draft in search and add a case; add TSK-W1-03 to the REQ-15 trace.

## manifest

```json
{
  "spec": "docs/spec/project-portfolio/spec.md",
  "read": [
    "docs/spec/project-portfolio/spec.md",
    "docs/spec/project-portfolio/manifest.yaml",
    "docs/spec/project-portfolio/test-cases.md",
    "docs/spec/project-portfolio/questions.md",
    "docs/spec/project-portfolio/review.md",
    "docs/specification/adr/adr-0001-tier-enforcement-in-repository.md",
    "docs/specification/adr/adr-0002-tier-enforcement-in-repository.md",
    "docs/grounding/project-portfolio/report.md",
    "docs/grounding/project-portfolio/prd.md"
  ],
  "rows": {
    "S1": {"verdict": "PASS", "quote": "`PUT` returns 403 `forbidden` (no hidden field is returned), `meta.editable` is false and no draft is returned", "source": "docs/spec/project-portfolio/spec.md", "severity": "none"},
    "S2": {"verdict": "PASS", "quote": "nothing is built yet", "source": "docs/spec/project-portfolio/spec.md", "severity": "none"},
    "S3": {"verdict": "FAIL", "quote": "returns 422 `validation` with `fields: [\"anonymised_summary\"]`", "source": "docs/spec/project-portfolio/spec.md", "severity": "should-fix"},
    "S4": {"verdict": "PASS", "quote": "Two tables, `project_public` and `project_restricted`, joined only for cleared viewers", "source": "docs/specification/adr/adr-0002-tier-enforcement-in-repository.md", "severity": "none", "covers": ["SDC-01", "SDC-02", "SDC-03", "SDC-04", "SDC-05", "SDC-06", "SDC-07", "SDC-08", "SDC-09"]},
    "S5": {"verdict": "PASS", "quote": "the draft returns 404 not_found; after a successful sync the same person (no longer a member) is still refused", "source": "docs/spec/project-portfolio/test-cases.md", "severity": "none"},
    "S6": {"verdict": "FAIL", "quote": "(accepted risk, bounded by the alert)", "source": "docs/spec/project-portfolio/spec.md", "severity": "should-fix"},
    "S7": {"verdict": "PASS", "quote": "DATABASE_URL=$POSTGRES_TEST_URL python -m pytest tests/verify -q -rs", "source": "docs/spec/project-portfolio/manifest.yaml", "severity": "none"},
    "S8": {"verdict": "FAIL", "quote": "Record schemas and the viewer-aware repository", "source": "docs/spec/project-portfolio/manifest.yaml", "severity": "should-fix"},
    "S9": {"verdict": "FAIL", "quote": "Draft records are excluded unless the viewer may edit them (BEH-05).", "source": "docs/spec/project-portfolio/spec.md", "severity": "should-fix"},
    "S10": {"verdict": "PASS", "quote": "Maintainer status is decided from the directory copy like the tier and is withheld with it while the copy is stale (BEH-08)", "source": "docs/spec/project-portfolio/spec.md", "severity": "none"}
  },
  "recommend": {
    "action": "pass",
    "reasons": [
      {"id": "1", "text": "S3 should-fix: the `fields` member of a 422 has two shapes (BEH-06 names, CTR-02 objects), PUT validation beyond the summary and a bad as_of are unspecified, and BEH-07 does not put the maintainer check before the request_id lookup."},
      {"id": "2", "text": "S6 should-fix: the directory copy of a leaver outlives a dead sync against the PRD's 24 h removal; the PM is not asked."},
      {"id": "3", "text": "S8 should-fix: TSK-W3-01 lacks the interfaces section that holds the record fields, and TSK-W2-02 lacks the data section."},
      {"id": "4", "text": "S9 should-fix: BEH-01 and BEH-05 disagree on a maintainer's draft in search, and the REQ-15 trace omits TSK-W1-03."}
    ]
  },
  "judge": {"mode": "new-chat"},
  "round": 3,
  "history": [
    {"round": 1, "action": "findings", "failed": ["S1", "S3", "S4", "S5", "S6", "S8", "S9"]},
    {"round": 2, "action": "findings", "failed": ["S1", "S3", "S6", "S8", "S9"]}
  ],
  "carried": [
    {"row": "S1", "status": "resolved", "quote": "`PUT` returns 403 `forbidden` (no hidden field is returned), `meta.editable` is false and no draft is returned"},
    {"row": "S3", "status": "resolved", "quote": "`FullRecord`, which adds `client_name`, `full_summary`, `status_state` (`draft`|`complete`) and `version` (the value the next `PUT` sends)"},
    {"row": "S6", "status": "still-open", "quote": "(accepted risk, bounded by the alert)"},
    {"row": "S8", "status": "resolved", "quote": "record_event(session, event, known_values) takes the set of stored values per filter name from its caller"},
    {"row": "S9", "status": "resolved", "quote": "A draft is not found (404 `not_found`) for anyone who may not edit it at that moment"}
  ],
  "escalation": null,
  "handoff": {
    "stage": "review-spec",
    "outcome": "pass",
    "next": "spec-pr-action",
    "forge": {
      "title": "spec: project-portfolio",
      "body-from": "docs/spec/project-portfolio/spec.md",
      "comment-from": "docs/spec/project-portfolio/review.md",
      "includable": [
        "docs/spec/project-portfolio/",
        "docs/specification/adr/adr-0001-tier-enforcement-in-repository.md",
        "docs/specification/adr/adr-0002-tier-enforcement-in-repository.md"
      ]
    }
  }
}
```
