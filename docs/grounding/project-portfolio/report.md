---
contract-version: 3
skill: ground-prd
skill-version: 3.0.0-rc.7
profile: github
kind: initiative
repo: tarento-sdd-poc/project-portfolio-api
role: tech-lead
lane: spec
model: claude-sonnet-5-5
---

# Grounding report — project-portfolio

PRD snapshot: `docs/grounding/project-portfolio/prd.md`, equal to meta `develop` (PR #3 merged; last change b634e5f203699553d17a4dac1e398bd7628b0cb3).

## in-or-out

This repo (`project-portfolio-api`, python-backend) is **in** for all five capabilities and for 13 of 17 requirements. Four requirements are visible states that the planned frontend repo `project-portfolio-web` renders (confirmed by the PM in Q2): REQ-03, REQ-04, REQ-10, REQ-16 are **out** here. CTR-01 and CTR-02 are both consumed by the portfolio app, whose server side is this repo.

| Id | Verdict | Note |
|---|---|---|
| CAP-01 .. CAP-05 | in | server-side search, tiering, records, directory sync, usage log and report |
| REQ-01, 02, 05, 06, 07, 08, 09, 11, 12, 13, 14, 15, 17 | in | server behaviour; nothing built yet |
| REQ-03, 04, 10, 16 | out | web owns the empty, searching, saving and loading states |
| CTR-01, CTR-02 | consumer | no client built yet |

## as-built

Nothing is built. This repo holds harness files only: no `src/`, no `pyproject.toml` or Makefile, no `docs/specification/`, and `tests/acceptance/` has no tests. Paths searched: `tests/acceptance`, `tests`, `docs`, `.harness`, `README.md`. `README.md` says only "Python / FastAPI". So for each in requirement nothing exists yet: REQ-01, REQ-02 (search), REQ-05, REQ-06 (record views), REQ-07, REQ-08, REQ-09 (record maintenance), REQ-11, REQ-12, REQ-13 (tiers and sign-in), REQ-14, REQ-15, REQ-17 (usage log, report, reference list).

## gaps

- Everything in CAP-01..CAP-05 must be built: record store (REQ-07..09), tier decision (REQ-05, 06, 11..13), search that never matches hidden fields for uncleared viewers (REQ-01, 02), usage log and adoption report (REQ-14, 15), reference-list load (REQ-17), CTR-01 directory sync, CTR-02 list loader.
- The API must give the web repo explicit error and timeout results so it can show REQ-04, REQ-10 and REQ-16 states (GRI-04).

## impact

No existing behaviour, data or callers change: the service is new. The only outside effect is on meta: the PRD wording "one app repo" (OPQ-03) was revised by the PM into decision PDC-25 (two repos), and the catalog status of both repos goes from `planned` to `live`.

## harness

No test command exists (no build manifest). `tests/acceptance/` exists but is empty, and nothing collects it. Engineering item GRI-03: `/write-spec` must set a test command (expected pytest) that collects `tests/acceptance/` and `tests/unit`.

## risks

- REQ-06 (hidden fields absent from anything delivered) and REQ-02 (search never matches hidden fields) are easy to break if the store returns whole records; the spec must filter server-side.
- REQ-11: the 24 h sync-age rule needs a stored last-successful-sync time and an admin alert path.
- Project keys are assumed to carry no client name (ASM-06 in the PRD).

## questions

- Q1 (OPQ-02, retention): answered A, PRD default kept; `changes_prd: false`.
- Q2 (OPQ-03, repo shape): answered A, two repos; `changes_prd: true`, and the live PRD now carries the grounding decision PDC-25 for it (OPQ-03 closed), so no further PRD revision is needed.

## manifest

```json
{
  "prd": "project-portfolio",
  "prd_source": {"repo": "tarento-sdd-poc/tarento-sdd-poc-meta", "via": "clone", "sha": "b634e5f203699553d17a4dac1e398bd7628b0cb3"},
  "read": [
    "docs/grounding/project-portfolio/prd.md",
    ".harness/profile.yaml",
    "AGENTS.md",
    "README.md",
    "tests/acceptance",
    "docs/grounding/project-portfolio/questions.md"
  ],
  "caps": [
    {"id": "CAP-01", "verdict": "in", "why": "server-side search and browse of the anonymised tier"},
    {"id": "CAP-02", "verdict": "in", "why": "server decides and delivers the full record to cleared viewers only"},
    {"id": "CAP-03", "verdict": "in", "why": "record store and maintainer rules"},
    {"id": "CAP-04", "verdict": "in", "why": "directory sync and tier decision"},
    {"id": "CAP-05", "verdict": "in", "why": "usage log, reference list and adoption report"}
  ],
  "reqs": [
    {"id": "REQ-01", "cap": "CAP-01", "verdict": "in", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]},
    {"id": "REQ-02", "cap": "CAP-01", "verdict": "in", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]},
    {"id": "REQ-03", "cap": "CAP-01", "verdict": "out", "why": "project-portfolio-web renders the empty-result state; this repo only returns an empty list"},
    {"id": "REQ-04", "cap": "CAP-01", "verdict": "out", "why": "project-portfolio-web renders the searching and failure states"},
    {"id": "REQ-05", "cap": "CAP-02", "verdict": "in", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]},
    {"id": "REQ-06", "cap": "CAP-02", "verdict": "in", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]},
    {"id": "REQ-07", "cap": "CAP-03", "verdict": "in", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]},
    {"id": "REQ-08", "cap": "CAP-03", "verdict": "in", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]},
    {"id": "REQ-09", "cap": "CAP-03", "verdict": "in", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]},
    {"id": "REQ-10", "cap": "CAP-03", "verdict": "out", "why": "project-portfolio-web renders the saving and failure states and keeps entered values"},
    {"id": "REQ-11", "cap": "CAP-04", "verdict": "in", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]},
    {"id": "REQ-12", "cap": "CAP-04", "verdict": "in", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]},
    {"id": "REQ-13", "cap": "CAP-04", "verdict": "in", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]},
    {"id": "REQ-14", "cap": "CAP-05", "verdict": "in", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]},
    {"id": "REQ-15", "cap": "CAP-05", "verdict": "in", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]},
    {"id": "REQ-16", "cap": "CAP-02", "verdict": "out", "why": "project-portfolio-web renders the loading and failure states"},
    {"id": "REQ-17", "cap": "CAP-05", "verdict": "in", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]}
  ],
  "contracts": [
    {"id": "CTR-01", "role": "consumer", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]},
    {"id": "CTR-02", "role": "consumer", "evidence": [], "searched": ["tests/acceptance", "tests", "docs", ".harness"]}
  ],
  "items": [
    {"id": "GRI-01", "route": "domain", "refs": ["REQ-15", "REQ-11", "CTR-01", "OPQ-02"], "text": "OPQ-02: retention of the usage log and the directory copy", "q": "Q1", "changes_prd": false},
    {"id": "GRI-02", "route": "product", "refs": ["REQ-03", "REQ-04", "REQ-10", "REQ-16", "OPQ-03"], "text": "OPQ-03: catalog lists two planned repos (api, web) where the PRD default says one app repo", "q": "Q2", "changes_prd": true},
    {"id": "GRI-03", "route": "engineering", "refs": ["REQ-01"], "text": "No build manifest or test command; tests/acceptance/ is empty and nothing collects it", "for_spec": "choose the test command and make it collect tests/acceptance and tests/unit"},
    {"id": "GRI-04", "route": "engineering", "refs": ["REQ-04", "REQ-10", "REQ-16"], "text": "Web renders waiting and failure states, so the API must expose timeout and error results", "for_spec": "define the API error and timeout contract the web repo relies on"},
    {"id": "GRI-05", "route": "auto-fix", "refs": ["REQ-01"], "text": "Meta service catalog lists project-portfolio-api and project-portfolio-web as planned", "fix": "set both to live in meta config/service-catalog before the spec gate"},
    {"id": "GRI-06", "route": "engineering", "refs": ["REQ-06", "REQ-02", "REQ-11"], "text": "Store, tier decision, directory sync schedule and sync-age tracking are undecided", "for_spec": "choose the store, the server-side field filtering, the sync job and the 24 h staleness check"}
  ],
  "programme_repos": ["tarento-sdd-poc-meta", "project-portfolio-api", "project-portfolio-web"],
  "harness": {"command": "none defined", "runs_acceptance": false, "item": "GRI-03"},
  "verdict": "in",
  "handoff": {"stage": "ground-prd", "outcome": "pass", "next": "write-spec"}
}
```
