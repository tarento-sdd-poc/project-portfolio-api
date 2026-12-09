---
status: superseded
date: 2026-12-09
concern: security-model
decision-makers: tech-lead
consulted: quality-engineer
informed: software-engineer
supersedes:
superseded-by: adr-0002-tier-enforcement-in-repository.md
---

# Enforce the visibility tier in one viewer-aware repository over a single records table

## Context and Problem Statement

The portfolio app shows every employee the anonymised fields of a project record, and shows the client name and full summary only to the cleared tier: pre-sales, delivery leadership, and members of that project (REQ-05, REQ-06, PRD decision PDC-03). A search must never match a hidden field for a viewer who cannot see it (REQ-02), and a stale or missing directory copy withdraws the cleared tier on the server for every request (REQ-11, REQ-12). `project-portfolio-api` is empty today (grounding searched `tests/acceptance`, `tests`, `docs` and `.harness`; `README.md` says only "Python / FastAPI", and `.harness/profile.yaml` names `src/` as the source root): there is no store, query layer or response type, so this repo sets the pattern. The later onboarding, induction and commercials initiatives (PRD decision PDC-02) will add more fields to the same record and must follow the same guard. The spec decision is SDC-05 in `docs/spec/project-portfolio/spec.md`.

## Decision Drivers

* A hidden field must never be read, matched or delivered for an uncleared viewer (REQ-02, REQ-06).
* One rule for later fields: every new field is given a tier when it is added.
* Search over about 2,000 records within 2 s at p95 (PRD performance nfr).
* A small, testable POC without extra tables to keep in step.

## Considered Options

* One records table with a single viewer-aware repository that builds the column list per tier
* Two tables, `project_public` and `project_restricted`, joined only for cleared viewers
* One table, fetch whole records and strip or filter in the API layer

## Decision Outcome

Chosen option: "One records table with a single viewer-aware repository that builds the column list per tier", because it keeps hidden columns off the query path for uncleared viewers while keeping one schema and one code path.

The repository takes a `Viewer` (tier and project memberships). For search it matches text only against the anonymised columns, plus the hidden columns for rows the viewer is cleared for; it selects the hidden columns in a second query limited to those cleared rows. Response types are split into `AnonymisedRecord` and `FullRecord`, and only the repository may construct a `FullRecord`.

### Consequences

* Good, because an uncleared viewer's SQL never names `client_name` or `full_summary`, so a view-layer bug cannot leak them.
* Good, because later initiatives add a field to one table and declare its tier once in the repository.
* Bad, because the guarantee lives in code: any query that bypasses the repository breaks it.
* Bad, because the repository is more complex than a plain select (two queries for cleared rows).

### Confirmation

A structural unit test (`tests/unit/test_tier_boundary.py`) fails if any module outside `portfolio/repository.py` references the hidden column names or builds a `FullRecord`. Acceptance tests prove REQ-02 and REQ-06 against an uncleared viewer, and the stale-sync case of REQ-11.

## Pros and Cons of the Options

### One records table with a single viewer-aware repository that builds the column list per tier

* Good, because there is one schema and one code path to review.
* Good, because hidden columns are not read for an uncleared viewer.
* Bad, because every future query must go through the repository, and only a test and review enforce that.

### Two tables, `project_public` and `project_restricted`, joined only for cleared viewers

* Good, because the uncleared code path cannot reach restricted data at all, and it is easy to explain in an audit.
* Bad, because two tables must be kept in step for one record, including draft and complete state.
* Bad, because every later field needs a placement decision across both tables.

### One table, fetch whole records and strip or filter in the API layer

* Good, because queries are the simplest.
* Bad, because hidden fields are read and matched for everyone, so one missed strip or filter leaks a client name (REQ-02, REQ-06).

## More Information

Requirements REQ-01, REQ-02, REQ-05, REQ-06, REQ-11, REQ-12. Spec decision SDC-05; answered in question Q5 of `docs/spec/project-portfolio/questions.md`. No earlier ADR exists in `docs/specification/adr`.
