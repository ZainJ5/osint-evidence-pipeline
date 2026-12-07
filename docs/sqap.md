# Software Quality Assurance Plan (IEEE 730) — OSINT Evidence Pipeline

**Status:** Final, version 1.0 (Milestone 3). Every section is complete and describes what the project actually
does; the evidence for each practice is named in the section. Results of applying this plan are in the SE431 M3
report (`docs/milestone3/SE431_M3_report.md`).

## Change history

| Version | Milestone | Author | Summary |
|---|---|---|---|
| 0.1 | M1 | Rabbin Batool | Scope and one-line outline per IEEE 730 section (SE431 M1 report §4) |
| 0.2 | M2 | Owner Rabbin Batool; drafted with AI assistance (AI usage log) | Sections 1–6, 8, 9, 10, 15 drafted; team review through the PR that adds this file |
| 1.0 | M3 | Zain Jamshaid (planned final lead: Ilsa Maryam); drafted with AI assistance (AI usage log) | Final: §7 and §11–14, 16 completed; three milestones instead of four; M3 roles, documents, metrics with actual values, tools and the full-history secret scan; reviewed by Rabbin Batool and Ilsa Maryam in the final M3 pull request |

Changes to this document go through a pull request reviewed by the SQA lead of the current milestone (§17).

---

## 1. Purpose

This plan defines how the team assures the quality of the OSINT Evidence Pipeline across the three milestones of the
SE423/SE431 joint project (the M1 plan named a fourth; the course has three, so its M4 items moved to M3). It covers these software items:

| Item | Location |
|---|---|
| M1 Source Collection | `pipeline/core/collection/` |
| M2 Snapshot Store & Evidence Extraction | `pipeline/core/snapshot/` |
| M3 Identity Resolution | `pipeline/core/identity/` |
| M4 Semantic Matching | `pipeline/core/matching/` |
| M5 Claim Verification & Scoring | `pipeline/core/scoring/` |
| Orchestration and shared contracts | `pipeline/core/{pipeline,ports,models,errors,inputs,intake,queries,skills}.py` |
| Interface layer (REST API, composition root) | `pipeline/interface/` |
| Persistence and external adapters | `pipeline/adapters/`, `migrations/` |
| Web UI | `ui/` |
| Tests and recorded API fixtures | `tests/` |

Out of scope: third-party services (GitHub, Codeforces, LeetCode, Anthropic APIs) other than through their adapters.

## 2. Reference documents

| Ref | Document |
|---|---|
| [R1] | SE423 M1 proposal, SE423 M2 and M3 reports (`docs/milestone2/SE423_M2_report.md`, `docs/milestone3/SE423_M3_report.md`) |
| [R2] | SE431 M1 report, SE431 M2 and M3 reports (`docs/milestone2/SE431_M2_report.md`, `docs/milestone3/SE431_M3_report.md`) |
| [R3] | IEEE Std 730-2014, Software Quality Assurance Processes |
| [R4] | IEEE Std 1012-2016, System, Software and Hardware Verification and Validation |
| [R5] | ISO/IEC 25010:2011, Product quality model |
| [R6] | ISO/IEC 29110 Basic profile |
| [R7] | Fagan, M. E., "Design and code inspections to reduce errors in program development", IBM Systems Journal, 1976 |
| [R8] | Tool documentation: Ruff 0.17.5, Pylint 4.1.4, pytest 8.4.2, pytest-cov 7.1.0, jsonschema 4.26.0, gitleaks 8.24.3 |
| [R9] | Project requirements (`docs/requirements.md`) and RTM v3 (SE431 M3 report §3) |
| [R10] | V&V plan (`docs/milestone2/vv-plan.md`), test designs and the M3 test execution report (`docs/milestone3/test-execution-report.md`) |
| [R11] | Basili, V. R., Caldiera, G., Rombach, H. D., "The Goal Question Metric Approach", 1994 |

## 3. Management

### 3.1 Organisation

Three members. The Team Lead and the SQA leads rotate per milestone so that every member leads each kind of
activity once.

| Milestone | Inspection lead | Static analysis lead | V&V plan lead | Black-box lead | White-box lead | SCM audit lead | Integrator |
|---|---|---|---|---|---|---|---|
| M1 | — | — | — | — | — | — | Rabbin Batool |
| M2 | Zain Jamshaid | Rabbin Batool | Ilsa Maryam | Rabbin Batool | Ilsa Maryam | — | Ilsa Maryam |
| M3 | — | — | — | Rabbin Batool | Ilsa Maryam | Zain Jamshaid | Zain Jamshaid |

M3 also has the final SQAP (planned: Ilsa Maryam), GQM (Zain Jamshaid) and the final risk register and audit (Team
Lead). Who actually did each M3 item is recorded in the SE431 M3 report §1.

### 3.2 Tasks per milestone

| Milestone | SQA tasks |
|---|---|
| M1 | Quality requirements (ISO/IEC 25010), RTM v1, SQAP outline, cost of quality, risk register v1 |
| M2 | This draft; Fagan inspection with an external inspector; static analysis; IEEE 1012 V&V plan; black-box and white-box test design; SCM quality gates; RTM v2; risk register update |
| M3 | Final SQAP; test execution and coverage report; GQM measurement programme; SCM audit (scm.md §7); final risk register, RTM v3, audit and CAPA closure |

### 3.3 Responsibilities

- Module owners write the tests and code for their module and fix defects raised against it.
- No member reviews their own module: every pull request needs approval from a member who is not the author
  (§6.1), and `.github/CODEOWNERS` requests the owning member's review automatically.
- In the inspection, authors never act as moderator, reader or recorder for their own artifact.

## 4. Documentation

| Document | Location | Owner | Review point |
|---|---|---|---|
| SE423 proposal / milestone reports | `docs/milestone{2,3}/SE423_M{2,3}_report.md` | Team Lead of the milestone | PR review before each submission |
| SE431 milestone reports | `docs/milestone{2,3}/SE431_M{2,3}_report.md` | SQA leads of the milestone | PR review before each submission |
| SQAP (this document) | `docs/sqap.md` | Rabbin Batool (M2 draft), Zain Jamshaid (M3 final) | M2, M3 |
| Requirements and RTM | `docs/requirements.md`, SE431 report RTM | Zain Jamshaid | every milestone |
| V&V plan | `docs/milestone2/vv-plan.md` | Ilsa Maryam | M2, updated M3 |
| Inspection report | `docs/milestone2/inspection-report.md` | Zain Jamshaid | M2 follow-up |
| Static analysis report | `docs/milestone2/static-analysis-report.md` | Rabbin Batool | M2 |
| Test design documents | `docs/milestone2/{blackbox,whitebox}-test-design.md`, `docs/milestone3/whitebox-test-design-m3.md` | Rabbin Batool, Ilsa Maryam | M2, M3 |
| Test execution and coverage report | `docs/milestone3/test-execution-report.md` | test leads of M3 | M3 |
| GQM report | `docs/milestone3/gqm-report.md` | Zain Jamshaid | M3 |
| SCM plan and audit | `docs/milestone2/scm.md`, `docs/milestone3/scm-audit.md` | Zain Jamshaid | M3 audit |
| Raw records | `docs/records/m2/`, `docs/records/m3/` | whoever produces the evidence | every milestone (§13) |
| API contract | `docs/api-contract.md` | Rabbin Batool | any API change |
| AI usage log | `docs/ai-usage-log.md` | every member for their own use | every milestone |
| README | `README.md` | Integrator of the milestone | every milestone |

## 5. Standards, practices, conventions and metrics

### 5.1 Standards and conventions

| Area | Convention | Enforced by |
|---|---|---|
| Style | PEP 8, line length 120, import order | `ruff check .`, `ruff format --check .` (CI) |
| Static analysis | Pylint score at least 9.9 / 10 | `pylint pipeline --fail-under=9.9` (CI) |
| Complexity | Cyclomatic complexity at most 10 per function | Ruff rule C901, `max-complexity = 10` |
| Architecture | `pipeline/core` never imports `pipeline.adapters` or `pipeline.interface` | grep step in CI (QR-09) |
| Error handling | No bare `except:`; every broad handler is logged and justified in the SE423 report | review checklist |
| Documentation | Docstring on every public class | Pylint, review checklist |
| Dependencies | Exact pinned versions in `pyproject.toml` | review checklist |
| Commits | Plain-sentence messages describing one step | review checklist |

### 5.2 Metrics

| Metric | Target | Source | Actual at M3 |
|---|---|---|---|
| Line coverage of `pipeline/core` | at least 60 % (gate); actual is reported per milestone | `pytest --cov` in CI | 99 % (line and branch) |
| Pylint score | at least 9.9 | CI | 10.00 |
| Max cyclomatic complexity | at most 10 | Ruff C901 | 7 |
| Defects | count by origin and severity; open Critical/High | issues labelled `defect` | 24 logged; 0 open Critical/High on the final build |
| Inspection rate | defects found per person-hour; NCLOC inspected per hour | inspection report §11 | M2 only |
| CI pass rate | share of green runs on `main` | GitHub Actions | 100 % of `main` pushes since the CI fix of 2026-11-22 |

These metrics feed the GQM programme (`docs/milestone3/gqm-report.md`).

## 6. Software reviews

### 6.1 Pull request review

Every change to `main` goes through a pull request that needs:

1. CI green (all quality gates in `docs/milestone2/scm.md` §3);
2. one approving review from a member who is not the author (branch protection on `main`);
3. a linked issue (`Closes #n`);
4. the checklist in `.github/pull_request_template.md` completed.

### 6.2 Fagan inspection (M2)

One formal inspection of the M2 build, following Fagan [R7]: planning, overview, preparation, meeting, rework and
follow-up. Roles: moderator, author, reader, recorder and inspectors, including one external inspector from a paired
team. Entry and exit criteria, the checklist, the defect log and the metrics are in
`docs/milestone2/inspection-report.md`.

### 6.3 Walkthroughs

Planned: a walkthrough of the black-box and white-box test designs at M3 before test execution. It was not held
as a meeting; the M3 white-box design and the test execution report are reviewed in the final M3 pull request by the
code owners of the tested modules.

## 7. Test

**Levels and where they live.**

| Level | Location | Purpose | Environment |
|---|---|---|---|
| Unit | `tests/unit/<module>/` | module behaviour, written test-first | in-memory fakes for every port |
| System | `tests/system/` | whole pipeline through `PipelineRun` and the REST API; failure injection; recovery (QR-05); response schema (QR-16) | fakes, FastAPI `TestClient` |
| Integration | `tests/integration/` (marker `integration`) | real PostgreSQL 16 and MinIO: migrations, repositories, the shared repository contract, tamper detection, races | CI service containers; `docker compose up` locally |
| Black-box | `tests/blackbox/` plus referenced cases | EP/BVA from the requirements (`docs/milestone2/blackbox-test-design.md`) | fakes |
| White-box | `tests/whitebox/` | basis paths from CFGs (`whitebox-test-design.md`, `whitebox-test-design-m3.md`) | fakes |
| Stress and performance | `tests/stress/` | NFR-01 (20 candidates under rate limits), NFR-03 timings | fakes, fake clock where possible |

**Test design techniques.** Test-driven development; equivalence partitioning and boundary value analysis;
basis-path testing with V(G) computed three ways and checked against Ruff; condition coverage for compound
predicates; fault injection; contract tests shared by every implementation of a port (LSP); schema validation of API
responses with `jsonschema`.

**Entry criteria for a test run on a build.** The build passes Ruff and Pylint; migrations apply to an empty
database; recorded fixtures exist for every external call.

**Exit criteria for a milestone.** Every Must FR has at least one passing automated test traced in the RTM (QR-02);
coverage of `pipeline/core` at least 60 %; zero open Critical/High defects (QR-06); all CI gates green on the commit
that is tagged; every failing test either fixed or recorded with a defect issue.

**Data.** Recorded API responses (`tests/fixtures/api/`) and frozen snapshots (`tests/fixtures/snapshots/`); no live
calls in automated tests. Personal data of real people is not used in tests.

**Records.** Every execution that a report quotes is saved in `docs/records/<milestone>/` with the command, the
commit and the date (§13). M3 results: `docs/milestone3/test-execution-report.md`.

## 8. Problem reporting and corrective action

### 8.1 Reporting

Every defect is a GitHub issue created from `.github/ISSUE_TEMPLATE/defect.md`, with:

- label `defect`;
- a severity label: `severity:critical`, `severity:high`, `severity:medium`, `severity:low`;
- an origin label: `origin:inspection`, `origin:static-analysis`, `origin:test`, `origin:demo`;
- the location, the requirement it affects and a reproducing test where possible.

Severity definitions:

| Severity | Meaning |
|---|---|
| Critical | Wrong verdict or data loss with no workaround |
| High | Wrong result in a reachable path, or a requirement not met |
| Medium | Incorrect behaviour in an edge case, or a robustness gap |
| Low | Maintainability, clarity or resource handling with no wrong result today |

### 8.2 Corrective and preventive action (CAPA)

Each defect issue records root cause, corrective action, preventive action, verification (the test or CI run that
proves the fix) and closure date. The fix lands in a pull request that references the issue; a failing test that
reproduces the defect is committed before the fix. The CAPA table is reported in each SE431 milestone report.

### 8.3 Deferral

A Low defect may be deferred with a written justification, an owner and a target milestone. Critical, High and
Medium defects block the milestone baseline.

## 9. Tools, techniques and methodologies

| Tool | Version | Use |
|---|---|---|
| Ruff | 0.17.5 | lint, formatting, McCabe complexity |
| Pylint | 4.1.4 | static analysis |
| pytest, pytest-asyncio, pytest-cov | 8.4.2, 1.5.0, 7.1.0 | unit, integration, system tests; coverage |
| jsonschema | 4.26.0 | validates API responses against the published OpenAPI schema (QR-16) |
| GitHub Actions | — | CI quality gates on every push and pull request |
| gitleaks | action v2 (gitleaks 8.24.3) | secret scanning: the new commits on every push and pull request; the full history on a manual run and every Monday |
| pre-commit | — | runs `ruff check` and `ruff format --check` before each local commit |
| Docker Compose | — | PostgreSQL 16 and MinIO (image pinned by digest) for integration tests |

Techniques: test-driven development, Fagan inspection, equivalence partitioning and boundary value analysis,
basis-path testing from control-flow graphs, GQM, fault injection, contract tests, schema validation.

## 10. Code control

- `main` is protected: changes only by pull request; one non-author approval; CI must pass; no force pushes or
  deletion.
- One branch per unit of work: `feature/<milestone>-<module>`, `fix/<milestone>-<topic>`, `docs/<milestone>-<topic>`.
- Merge commits only, so each branch's commit sequence stays visible on `main`.
- Each milestone is baselined with an annotated tag (`m1-baseline`, `m2-baseline`, …) on a commit whose CI run is
  green. Baselines are never moved.
- Database schema changes are numbered migrations (`migrations/NNN_*.sql`) versioned with the code.
- Details and the audit checklist: `docs/milestone2/scm.md`.

## 11. Media control

| Item | Medium and protection |
|---|---|
| Source, tests, migrations, documents | Git repository on GitHub; `main` protected (§10); every developer has a full clone, so the history exists in several places |
| Baselines | annotated tags (`m2-baseline`, `m3-baseline`), never moved |
| Recorded API fixtures and frozen snapshots for tests | `tests/fixtures/`, versioned with the code |
| Test and analysis records | `docs/records/`, versioned with the code |
| CI logs and coverage artifacts | GitHub Actions, kept 90 days; the parts a report relies on are copied to `docs/records/` |
| Secrets (API tokens, database passwords) | never in the repository: environment variables only (`.env` is ignored by Git; `.env.example` holds placeholders); checked by gitleaks |
| Candidate data in a running system | PostgreSQL and MinIO volumes of the deployment; deleted on request (FR-16) and after the demo |

## 12. Supplier control

| Supplier | Control |
|---|---|
| Python packages | exact versions pinned in `pyproject.toml`; a version change is a reviewed pull request that must pass CI (pytest was pinned to 8.4.2 after 9.2 crashed internally) |
| UI packages | `ui/package-lock.json` committed |
| Container images | PostgreSQL `postgres:16`; MinIO pinned by digest after `minio/minio` disappeared from Docker Hub (risk R-06) |
| GitHub, Codeforces, LeetCode APIs | official endpoints only (NFR-08, CI check); per-source rate limits that respect each API's terms (Codeforces 2 s); recorded fixtures for tests; a token from the environment for GitHub (risk R-01) |
| Anthropic API (optional) | used only when `ANTHROPIC_API_KEY` is set; the default and every test use the deterministic `RuleBasedClaimProvider`; claims are stored per run so replay never calls the API again (risk R-02) |
| GitHub Actions and actions used | pinned to major versions (`actions/checkout@v4`, `gitleaks/gitleaks-action@v2`) |

## 13. Records collection, maintenance and retention

| Record | Where | Retention |
|---|---|---|
| Tool outputs quoted by a report (test runs, coverage, Ruff, Pylint, complexity, performance, red runs, CI extracts, secret scan) | `docs/records/m2/`, `docs/records/m3/` | permanent (versioned) |
| Defects and their CAPA | GitHub issues labelled `defect`, plus the register in each SE431 report | permanent |
| Reviews | pull request reviews and comments on GitHub | permanent |
| Inspection package and baseline | `docs/milestone2/inspection-report.md`, `docs/records/m2/inspection-baseline.sha256` | permanent |
| GQM data | `docs/records/m3/gqm-metrics.json` (`tools/gqm_metrics.py`) | permanent |
| CI logs and coverage artifacts | GitHub Actions | 90 days; copied as above when a report relies on them |
| AI usage | `docs/ai-usage-log.md` | permanent |

Every record file starts with the command, the commit and the date it was produced, and records are produced again
after the last change before a submission.

## 14. Training

The plan was short internal sessions before M2 (Fagan roles, reading Ruff and Pylint output) and before M3 (EP/BVA,
basis path). No separate sessions are recorded. Each technique was learned by applying it to a member's own module,
with review by another member: Fagan roles in the M2 inspection, EP/BVA in the black-box design, basis-path testing
in both white-box designs, GQM and the SCM audit at M3. Course material and the documents in §2 are the reference.
Each member prepares to explain their own modules and quality work for the individual Q&A.

## 15. Risk management

The risk register is maintained in the SE431 milestone report (M1 §7, M2 §5, M3 §5) and updated at every milestone
with status, mitigation evidence and residual risk.

| Step | Practice |
|---|---|
| Identify | Any member may add a risk; inspection, static analysis and test results are reviewed for new risks each milestone |
| Assess | Likelihood and impact rated H/M/L; exposure = likelihood × impact |
| Mitigate | Each risk has an owner and a concrete mitigation with evidence (test, CI step, document) |
| Monitor | Status and residual exposure re-rated at each milestone; closed risks stay in the register with their evidence |
| Escalate | A risk rated H/H, or one that threatens a milestone deliverable, is raised with the instructor |

## 16. Glossary

| Term | Meaning |
|---|---|
| OSINT | Open-source intelligence: information from public sources |
| Snapshot | A raw API response frozen with its SHA-256 hash, the basis of every later result |
| Evidence node | One fact extracted from a snapshot (a skill, a repository, an achievement), with the JSON locator it came from |
| Claim | A statement extracted from the resume (skill, years, rating, solved count) |
| Verdict | supported, partially supported or unsupported, with the evidence node ids behind it |
| Match signal | One reason two accounts may belong to the same person (name, email, cross-link, handle) |
| Link confidence | The combined strength of the match signals; an account is linked when it reaches the threshold |
| Replay | Recomputing a finished run from its stored snapshots and claims, with no network |
| Resume | Finishing a run that stopped after its snapshots were frozen, from those snapshots only |
| CAPA | Corrective and preventive action |
| RTM | Requirements traceability matrix |
| GQM | Goal, Question, Metric |
| EP, BVA | Equivalence partitioning, boundary value analysis |
| CFG, V(G) | Control flow graph; McCabe cyclomatic complexity |
| LSP | Liskov substitution principle; checked by contract tests shared by every implementation of a port |

## 17. SQAP change procedure and history

Changes go through a pull request reviewed by the SQA lead of that milestone; the change history table at the top
records version, milestone, author and summary.
