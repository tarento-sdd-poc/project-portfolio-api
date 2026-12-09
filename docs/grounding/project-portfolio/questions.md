# Questions — project-portfolio

## Q1 of 2 — How long are the usage log and the directory copy kept? (OPQ-02)

- question: Which retention periods should the spec build in for the usage log (requirement REQ-15) and the synced directory copy (requirement REQ-11, contract CTR-01), per open question OPQ-02?
- scenario: The portfolio app keeps usage events (role, event type, filters, project key, time; no user id, no search text) under requirement REQ-15, and a server-side copy of each employee's identity, roles and project memberships synced from the company directory under contract CTR-01 and requirement REQ-11. The PRD's data-flow table already cites 400 days and removal within 24 h of leaving the directory, but open question OPQ-02 is still open, owned by the PM, non-blocking, required by spec. `/write-spec` would otherwise guess a purge schedule, and retention is a business and privacy call.
- example: The usage log is kept for 400 days, then its events are deleted. The directory copy (identity, roles, project membership) is removed within 24 h of an employee leaving the company directory. The retention periods are confirmed by the PM in grounding (open question OPQ-02).
- recommendation: A — It is the PRD's own default, it already serves the weekly adoption report (requirement REQ-15), and it needs no PRD change. B and C each reopen a decision the readiness rounds settled.
- options:
  - A: Confirm the PRD default: usage log 400 days; directory copy removed within 24 h of the employee leaving the directory. Pros: Matches the PRD's data-flow table, so no PRD change; covers a full year of weekly reporting plus margin. Cons: Needs a scheduled purge per store; longer than a plain 12 months.
  - B: Usage log 180 days; directory copy as in A. Pros: Less retained data, smaller privacy exposure. Cons: The adoption report (requirement REQ-15) loses year-on-year weeks; PRD changes.
  - C: Usage log 24 months; directory copy as in A. Pros: Supports multi-year trends for the product owner. Cons: More data held longer than the no-search-text decision PDC-14 assumes; PRD changes.
- raiser: tech-lead
- blocks: false
- kind: data-flow
- answer: A — Confirm the PRD default: usage log 400 days; directory copy removed within 24 h of the employee leaving the directory
- round: 1
- applies-to: 1
- changes_prd: false

## Q2 of 2 — Which repo hosts the portfolio app? (OPQ-03)

- question: Which repos host the portfolio app, given that meta's service catalog now lists two planned repos where the PRD default says "one new app repo" (open question OPQ-03)?
- scenario: The PRD's default for OPQ-03 (confirmed by the PM in readiness as decision PDC-18) is "one new app repo, added to the service catalog before grounding". Meta's `develop` catalog has since added two planned repos: `project-portfolio-api` (python-backend; this repo, currently empty) and `project-portfolio-web` (nextjs-frontend). Some requirements are visible states that only a frontend can render: the searching state (requirement REQ-04), the empty-result message (requirement REQ-03), the saving state with kept values (requirement REQ-10) and the record loading state (requirement REQ-16). The server-side rules belong here. `/write-spec` cannot tell which repo owns each requirement until the PM confirms the two-repo shape. Both repos are still marked `planned` in the catalog, not `live`.
- example: The portfolio app is built in two repos listed in the service catalog: `project-portfolio-api` (server-side records, tiers, search, directory sync, usage log, reference list) and `project-portfolio-web` (the searching, empty, saving and loading states). Both are `live` before the spec gate (open question OPQ-03).
- recommendation: A — It matches what the catalog and the two scaffolded repos already say, and the visible-state requirements need a frontend to exist. It does change the PRD's "one app repo" wording, so the PM would revise it live afterwards.
- options:
  - A: Confirm two repos: `project-portfolio-api` owns the server-side behaviour and `project-portfolio-web` owns the visible states (REQ-03, REQ-04, REQ-10, REQ-16); catalog entries move from `planned` to `live`. Pros: Matches the catalog and the scaffolded stacks; keeps hidden fields off the client by design (requirement REQ-06). Cons: The PRD says "one app repo", so it needs a `/write-prd` revise-live; each visible state needs a web counterpart spec.
  - B: Keep the PRD's single-repo default: `project-portfolio-api` hosts everything and `project-portfolio-web` is out of scope. Pros: No PRD change; one spec covers all 17 requirements. Cons: A Python/FastAPI repo would serve the UI states, contradicting the planned Next.js repo, which stays empty.
  - C: Two repos, web deferred: this initiative ships only the API and the visible-state requirements move to a later initiative. Pros: Smallest first spec; the API contract is proven first. Cons: Four live requirements go unserved, which changes the scope and journeys the PM approved.
- raiser: tech-lead
- blocks: false
- kind: scope
- answer: A — Confirm two repos: project-portfolio-api owns the server-side behaviour and project-portfolio-web owns the visible states (REQ-03, REQ-04, REQ-10, REQ-16); catalog entries move from planned to live
- round: 1
- applies-to: 2
- changes_prd: true
