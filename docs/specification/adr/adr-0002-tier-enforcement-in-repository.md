---
status: accepted
date: 2026-12-10
concern: security-model
decision-makers: tech-lead
consulted: quality-engineer
informed: software-engineer
supersedes: adr-0001-tier-enforcement-in-repository.md
---

# Enforce the visibility tier in one viewer-aware repository over a single records table

## Context and Problem Statement

The portfolio app shows every employee the anonymised fields of a project record, and shows the client name and full summary only to the cleared tier: pre-sales, delivery leadership, and members of that project (REQ-05, REQ-06, PRD decision PDC-03). A search must never match a hidden field for a viewer who cannot see it (REQ-02, PRD decision PDC-11), and a stale or missing directory copy withdraws the cleared tier on the server for every request (REQ-11, REQ-12). `project-portfolio-api` is empty today (grounding searched `tests/acceptance`, `tests`, `docs` and `.harness`; `README.md` says only "Python / FastAPI", and `.harness/profile.yaml` names `src/` as the source root): there is no store, query layer or response type, so this repo sets the pattern. The later onboarding, induction and commercials initiatives (PRD decision PDC-02) will add more fields to the same record and must follow the same guard. The spec decision is SDC-05 in `docs/spec/project-portfolio/spec.md`.

This record supersedes ADR 0001, which chose the same outcome. `/review-spec` found that ADR 0001 listed a third option (one table, fetch whole records and strip or filter in the API layer) that reads and matches hidden fields for every viewer, which the PRD Security NFR and PDC-11 rule out. That approach is not an option under the PRD, so it is recorded here as rejected and not as a considered option.

## Decision Drivers

* A hidden field must never be read, matched or delivered for a viewer who is not cleared for that record (REQ-02, REQ-06).
* One rule for later fields: every new field is given a tier when it is added.
* Search over about 2,000 records within 2 s at p95 (PRD performance nfr).
* A small, testable POC without extra tables to keep in step.

## Considered Options

* One records table with a single viewer-aware repository that builds the column list per tier
* Two tables, `project_public` and `project_restricted`, joined only for cleared viewers

## Decision Outcome

Chosen option: "One records table with a single viewer-aware repository that builds the column list per tier", because it keeps hidden columns off the query path for viewers who are not cleared while keeping one schema and one code path.

The repository takes a `Viewer` (tier and project memberships). Clearance is per record: pre-sales and delivery leadership are cleared for every record, a member only for the keys in their memberships. For search it matches text only against the anonymised columns, plus the hidden columns for rows the viewer is cleared for; it selects the hidden columns in a second query limited to those cleared rows. A viewer with no clearance has statements that never name a hidden column; a member's statements name them only under a condition on the project keys in their memberships. Response types are split into `AnonymisedRecord` and `FullRecord`, and only the repository may construct a `FullRecord`.

Rejected as outside the PRD: fetching whole records and stripping or filtering in the API layer, because hidden fields would be read and matched for every viewer (PDC-11).

### Consequences

* Good, because a viewer with no clearance has SQL that never names `client_name` or `full_summary`, so a view-layer bug cannot leak them.
* Good, because later initiatives add a field to one table and declare its tier once in the repository.
* Bad, because the guarantee lives in code: any query that bypasses the repository breaks it.
* Bad, because the repository is more complex than a plain select (two queries for cleared rows).

### Confirmation

A structural unit test (`tests/unit/test_tier_boundary.py`) fails if any module outside `portfolio/repository.py` references the hidden column names or builds a `FullRecord`. Acceptance tests prove REQ-02 and REQ-06 against a viewer who is not cleared, and the stale-sync case of REQ-11.

## Pros and Cons of the Options

### One records table with a single viewer-aware repository that builds the column list per tier

* Good, because there is one schema and one code path to review.
* Good, because hidden columns are not read for a viewer who is not cleared.
* Bad, because every future query must go through the repository, and only a test and review enforce that.

### Two tables, `project_public` and `project_restricted`, joined only for cleared viewers

* Good, because the code path for a viewer who is not cleared cannot reach restricted data at all, and it is easy to explain in an audit.
* Bad, because two tables must be kept in step for one record, including draft and complete state.
* Bad, because every later field needs a placement decision across both tables.

## More Information

Requirements REQ-01, REQ-02, REQ-05, REQ-06, REQ-11, REQ-12. Spec decision SDC-05; answered in questions Q5 and Q7 of `docs/spec/project-portfolio/questions.md`. Supersedes `adr-0001-tier-enforcement-in-repository.md`.
