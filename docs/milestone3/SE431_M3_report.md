# OSINT Evidence Pipeline — SE431 Milestone 3

Final SQAP, test execution, GQM, risk register, audit and CAPA closure. SE431 Software Quality Assurance, joint
project with SE423, Fall 2026. Instructor: Dr. Mian Muaz Razaq. Team: Zain Jamshaid (2023772), Rabbin Batool
(2023586), Ilsa Maryam (2023258). Repository: https://github.com/ZainJ5/osint-evidence-pipeline

This document is the entry point for the Milestone 3 quality work. It holds RTM v3, the final defect and CAPA
register, risk register v3 and the final audit. Each other rubric deliverable has its own document, linked in §1.
Every quality activity was applied to the final build described in
[`SE423_M3_report.md`](SE423_M3_report.md): `main` plus the M3 pull requests, integrated in the final pull request
from `chore/m3-final-integration`. That pull request (#95) was merged on 2026-12-07 and its merge commit (`d64b6f0`)
is tagged `m3-baseline`.

## 1. Roles and deliverables for Milestone 3

The SQAP (§3.1) planned the M3 leads as: black-box execution Rabbin Batool, white-box execution Ilsa Maryam, SCM
audit Zain Jamshaid, and the final SQAP Ilsa Maryam. The table records who actually did each item. Several planned
items were completed by Zain Jamshaid in the final integration pull request, and the planned owners review them there
as code owners. This is reported as it happened (see risk R-08).

| Deliverable | Planned lead | Done by | Reviewers | Document |
|---|---|---|---|---|
| Final SQAP (IEEE 730) | Ilsa Maryam | Zain Jamshaid (from Rabbin Batool's M2 draft) | Rabbin Batool, Ilsa Maryam | [`docs/sqap.md`](../sqap.md) |
| Final test execution and coverage report | Rabbin Batool (BB), Ilsa Maryam (WB) | Zain Jamshaid | Rabbin Batool, Ilsa Maryam | [test-execution-report.md](test-execution-report.md) |
| White-box extension (5 functions) | Ilsa Maryam | Zain Jamshaid | Ilsa Maryam | [whitebox-test-design-m3.md](whitebox-test-design-m3.md) |
| GQM measurement programme | Zain Jamshaid | Zain Jamshaid | Rabbin Batool, Ilsa Maryam | [gqm-report.md](gqm-report.md) |
| SCM audit | Zain Jamshaid | Zain Jamshaid | Rabbin Batool, Ilsa Maryam | [scm-audit.md](scm-audit.md) |
| RTM v3, defect/CAPA register, risk register v3, final audit | Team Lead M3 (Zain Jamshaid) | Zain Jamshaid | all | this document |
| Refactorings S1, S2 and failure-injection tests | Ilsa Maryam | Ilsa Maryam | Rabbin Batool, Zain Jamshaid | SE423 M3 report §3, §4 |
| Shared repository contract (LSP) | Rabbin Batool | Rabbin Batool; PostgreSQL run and fake fix by Zain Jamshaid | Zain Jamshaid | PR #82, M3-DEF-04 |
| NFR-03, QR-05, QR-16, INS-10 fixes and tests | Zain Jamshaid, Rabbin Batool (INS-10, QR-16) | Zain Jamshaid | Rabbin Batool (code owner of persistence and API) | test execution report §5–6 |

Raw evidence (tool outputs, coverage, CI extracts, red runs, GQM data) is in [`docs/records/m3/`](../records/m3/).

## 2. Final quality status

| Measure | Value on the final build | Source |
|---|---|---|
| Automated tests | 839: 811 without integration (local) and all 839 including 28 integration tests on PostgreSQL 16 and MinIO (CI) | `coverage-full.txt`, `ci-run.txt` |
| Coverage of `pipeline.core` | 1,709 statements, 16 missed; 396 branches, 11 partial: **99 %** line and branch (gate 60 %) | `coverage-full.txt` |
| Black-box cases | 221 IDs (227 items), all passed | test execution report §3 |
| White-box cases | 10 functions, 77 items, all passed, 100 % branch coverage of every target function | test execution report §4 |
| Static analysis | Ruff 0 findings, format clean, Pylint 10.00/10 (gate 9.9), max V(G) 7 (gate 10) | `static-analysis/` |
| Secret scanning | full history (109 commits): no leaks | `secret-scan-full-history.txt` |
| Must FRs with a passing test (QR-02) | 15 of 15 | §3 |
| Defects found at M3 | 5 by tests (3 High, 1 Medium, 1 Low) + INS-10 carried from M2 | §4 |
| Open Critical/High defects (QR-06) | 0 on the final build. M3-DEF-01..03 are fixed in the final pull request and their issues close when it merges | §4 |
| Quality requirements not verified | QR-01 (no labelled corpus) | §3.2, §6.3 |
| Inspection meeting (M2) | not held; exit criteria X6, X7 open | §6.1 |

## 3. Requirements Traceability Matrix, version 3

Changes from v2: the evidence column adds the M3 tests, and the status reflects execution on the final build.
Status: **Verified** (passing automated tests cover the requirement), **Partial** (gap stated), **Not verified**.

### 3.1 Functional requirements

| ID | Implemented in | Test evidence (final build) | Status |
|---|---|---|---|
| FR-01 | `core/inputs.py` `CandidateInput`; `pipeline.py` stores `CandidateRecord` | BB-FR01-01..36; WB-INP-01..11; `tests/blackbox/test_bb_api.py` | Verified |
| FR-02 | `core/collection/github.py` (REST commits endpoint, D2) | `test_source_collectors.py`, `test_collector_contract.py`; live run against the GitHub API in the demo rehearsal on 2026-12-07 (SE423 M3 §1.4) | Verified |
| FR-03 | `core/collection/codeforces.py` | `test_source_collectors.py`; live run at M2 | Verified |
| FR-04 | `core/collection/leetcode.py` (GraphQL) | `test_source_collectors.py`; live run at M2 | Verified |
| FR-05 | `collector.py` `_fetch`, `rate_limiter.py`, `runner.py` | BB-FR05-01..34 and R01..R11; WB-COL-01..07; WB-INP-19..25; `test_rate_limiter.py` (incl. reuse across loops, cancelled wait); stress tests | Verified |
| FR-06 | `core/snapshot/store.py` (per-candidate keys since INS-10); migrations 001–003 | `test_snapshot_store.py`, `test_ins10_delete_freeze_race.py`; `tests/integration/test_minio.py`, `test_postgres.py` | Verified |
| FR-07 | `core/snapshot/parsers.py`, `extractor.py` | `test_parsers.py`, `test_extractor.py` (determinism with 1 and 4 workers); BB-FR07-01..03 | Verified |
| FR-08 | `core/identity/` | `tests/unit/identity/*`; WB-IDN-01..04; system test with three linked accounts | Verified on fixtures; precision on real profiles not measured (QR-01) |
| FR-09 | `resolver.py` `_link`; evidence filtered by linked handles; `RunConfig` threshold in (0, 1] | BB-FR09-01..10, R01..R09, BB-FR01-21..24, 37; WB-IDN-05..07; `test_unlinked_account_evidence_is_excluded` | Verified |
| FR-10 | `core/matching/normalizer.py`, `matcher.py`, `vector_index.py` | `tests/unit/matching/*`; BB-FR10-01..23, R01..R06; WB-INP-12..18 | Verified |
| FR-11 | `core/scoring/claims.py`; `RuleBasedClaimProvider` (default) or `ClaudeClaimProvider` with an API key | `test_claims.py`, `test_rule_claims.py`, `test_claude_llm.py` (SDK mocked); claims reused on replay and resume | Verified with the deterministic extractor; accuracy on real resumes not measured (QR-01) |
| FR-12 | `core/scoring/rules.py`, `verifier.py` | `test_skill_rule.py`, `test_rating_rule.py`, `test_solved_rule.py`; BB-FR12-01..16, R01..R12; WB-SCO-01..06, 12..19 | Verified on fixtures; corpus accuracy not measured (QR-01) |
| FR-13 | `core/scoring/scoring.py` | `test_scoring.py`; BB-FR13-01..17, R01..R07; WB-SCO-07..11 | Verified |
| FR-14 | `pipeline.py` `replay` | replay system tests; BB-FR14-01..04, R01..R02; INS-02/03/06 tests; replay after resume (`test_recovery.py`); `test_pipeline_postgres.py` | Verified |
| FR-15 | `pipeline/interface/api.py`, `schemas.py` (11 endpoints); web UI | `test_api.py`, `test_api_ui.py`, `test_api_schema.py`; BB-FR15-01..13, R01..R02 | Verified |
| FR-16 | `pipeline.py` `delete_candidate`; `PostgresEraser`; FK cascade | delete tests (unit, system, integration); INS-10 race tests (unit and PostgreSQL/MinIO) | Verified |

### 3.2 Non-functional and quality requirements

| ID | Test evidence (final build) | Status |
|---|---|---|
| NFR-01 / QR-08 | `tests/stress/test_collection_stress.py` (20 candidates, overlapping sources, no gap below 75 % of the interval) in every CI run; INS-01 test | Verified |
| NFR-02 / QR-04 | `test_one_source_failing_gives_partial_run_with_other_evidence`; BB-NFR02-01..05, R01..R03; failure injection F1–F3 | Verified |
| NFR-03 / QR-07 | `tests/stress/test_nfr03_performance.py`: 50-repository collection in 106 s of virtual time (budget 300 s); top-10 over 10,000 vectors median 4.9 ms (budget 300 ms) | Verified (after M3-DEF-01) |
| NFR-04 / QR-10 | 99 % coverage of `pipeline.core`; every port has a fake; the shared repository contract passes for the fake and PostgreSQL | Verified |
| NFR-05 / QR-11 | Ruff 0, Pylint 10.00, max V(G) 7; CI gates; Pylint design limits instead of global disables (CAPA-SA-5) | Verified |
| NFR-06 / QR-13 | `test_log.py` (email scrubbing), `test_rationale_does_not_store_the_email_address`; gitleaks on every push and over the full history (109 commits, no leaks) | Verified |
| NFR-07 / QR-05 | Replay tests; `tests/system/test_recovery.py` (kill during extraction, resume: 0 fetches, same evidence and score); restart test on PostgreSQL and MinIO; WB-REC-01..07 | Verified (after M3-DEF-02) |
| NFR-08 | CI grep for browser automation; collectors use official endpoints | Verified |
| QR-01 | Labelled 10-profile corpus with consenting volunteers | **Not verified**: no corpus was collected (§6.3) |
| QR-02 | 15 of 15 Must FRs have ≥ 1 passing automated test (§3.1) | Verified |
| QR-03 | `test_every_positive_component_cites_evidence`, `test_every_cited_evidence_node_resolves_to_a_snapshot_of_the_run` | Verified |
| QR-06 | 0 open Critical/High defects on the final build (§4) | Verified on merge of the final PR |
| QR-09 | CI dependency-direction step | Verified |
| QR-12 | `test_new_source_plugs_in_without_editing_existing_code` | Verified |
| QR-14 | unit and MinIO tamper tests | Verified |
| QR-15 | run id on every value object; cited-node test | Verified |
| QR-16 | `tests/system/test_api_schema.py`: every success and error response of every endpoint validates against `/openapi.json` | Verified (after M3-DEF-03) |

## 4. Final defect and CAPA register

All defects since M2, with their final status. Severity per SQAP §8.1. Root cause, corrective and preventive action
and verification for the M2 items are in the source documents; the M3 items are detailed in the test execution
report §6 and in their GitHub issues.

| ID (issue) | Origin | Sev. | Summary | Corrective action | Verification | Status |
|---|---|---|---|---|---|---|
| INS-01 (#39) | Inspection | High | Rate limiters not shared across runs | One runner per `PipelineRun` | INS-01 test | Closed (M2) |
| INS-02 (#40) | Inspection | High | Reused job id broke replay | `JOB_CONFLICT` | INS-02 test | Closed (M2) |
| INS-03 (#41) | Inspection | Medium | Replay used the current threshold | Resolver from `run.config` | INS-03 test | Closed (M2) |
| INS-04 (#42) | Inspection | Medium | Unexpected exception left a run `running` | `UNEXPECTED_ERROR`, re-raise | INS-04 test | Closed (M2) |
| INS-05 (#43) | Inspection | Medium | Fractional years compared with whole years | days / 365.25 | INS-05 test | Closed (M2) |
| INS-06 (#44) | Inspection | Low | `score_identical` compared only the total | compare whole report | INS-06 test | Closed (M2) |
| INS-07 (#45) | Inspection | Low | Replay extracted twice | reuse nodes | INS-07 test | Closed (M2) |
| INS-08 / WB-DEF-01 (#46) | Inspection, white-box | Low | NaN/inf weights accepted | finite check | WB-SCO-07..11 | Closed (M2) |
| INS-09 (#47) | Inspection | Low | Hop link more confident than its intermediate link | weakest-link cap | INS-09 test | Closed (M2); design question for the meeting |
| INS-10 (#48) | Inspection | Low | Delete vs freeze race on shared blobs | per-candidate blob keys (D19) | unit and integration race tests | **Closed at M3** (closes on merge) |
| INS-11 (#49) | Inspection | Low | HTTP client never closed | lifespan calls `aclose()` | shutdown test (PR #77) | Closed (M2) |
| INS-12 (#50) | Inspection | Low (test) | Stress test bypassed the orchestrator | covered by INS-01 test | — | Closed (M2) |
| BB-DEF-01..04 (#51–#54) | Black-box | Medium ×2, Low ×2 | `RunConfig` and job validation gaps | `_check_int`, `_check_number`, strip | BB cases now pass | Closed (M2) |
| REV-01 (#55) | Review | Medium | Email address in persisted rationale | removed | test | Closed (M2) |
| REV-02 (#56) | Review | Low (test) | Flaky stress test | grant-time measurement, tolerance | 150 green CI runs, no stress failure | Closed (M2), confirmed at M3 |
| CI-01 (#57) | CI | High | `ci.yml` invalid YAML | PR #72 | every CI run since | **Closed at M3** (issue closed 2026-12-07) |
| M3-DEF-01 (#89) | Test (NFR-03) | High | Vector search median 1,786 ms | NumPy matrix product | 4.9 ms | Fixed; closes on merge |
| M3-DEF-02 (#90) | Test (QR-05) | High | Interrupted run cannot be resumed | `collected_at`, `resume`, endpoint | recovery tests | Fixed; closes on merge |
| M3-DEF-03 (#91) | Test (QR-16) | High | Incomplete published schema, two error shapes | response models, `ErrorOut`, handlers | schema tests | Fixed; closes on merge |
| M3-DEF-04 (#92) | Test (contract) | Medium | In-memory fake overwrote rows | insert-only fake | contract on both | Fixed; closes on merge |
| M3-DEF-05 (#93) | Test | Low | Limiter failed on a second event loop | per-loop primitives | limiter tests | Closed |

**Other quality findings and their CAPA status.**

| ID | Source | Finding | Action | Status |
|---|---|---|---|---|
| SA-01..73 | Static analysis (M2) | 67 Pylint findings and configuration items | fixed at M2 | Closed |
| CAPA-SA-1..3 | Static analysis | shadowing, weak CI gate, useless disable | fixed at M2 | Closed |
| CAPA-SA-4 | Static analysis | Ruff findings reached CI before review | pre-commit hook (PR #78) | Closed |
| CAPA-SA-5 | Static analysis | global Pylint disables hid future growth | design limits at the current maximum (`pyproject.toml`) | Closed at M3 |
| SA R-1 | Static analysis | port methods lacked contracts | port docstrings (PR #69) | Closed |
| SA R-2 | Static analysis | Pylint not run on `tests/` | reviewed at M3: kept as is; Ruff (E, F, B, SIM) checks tests, Pylint's test-code findings are mostly noise | Closed (accepted) |
| SA R-3 | Static analysis | most complex function had no basis-path tests | WB-INP-01..11 | Closed at M3 |
| VV-AN-01 | V&V plan | flaky stress test | 150 green CI runs, no stress failure | Closed at M3 |
| VV-AN-02 / WB-OBS-01 | V&V, white-box | `raise None` path in `_fetch` | `NO_ATTEMPT` error (PR #73) | Closed |
| VV-AN-03 | V&V plan | QR-07 said "M4" | re-baselined to M3 | Closed |
| VV-AN-04 / WB-OBS-02 | V&V, white-box | threshold 0 links accounts with no signal | `RunConfig` requires > 0 | Closed at M3 |
| SCM-01..07 | SCM audit | see §6.2 | see §6.2 | 4 closed, 3 open |
| A1–A4 | GQM report | see GQM report §5 | see GQM report §5 | see there |

**Preventive actions adopted at M3.** Log a defect as an issue when it is found and close it from the fixing pull
request (A1); every NFR and QR gets its own automated test (A3: NFR-03, QR-05 and QR-16 tests were each the first to
find their defect); every fix branch starts with a test-only commit whose red result is recorded
(`docs/records/m3/red-runs.txt`); a weekly full-history secret scan.

## 5. Risk register, version 3

Probability (P) and impact (I) are L/M/H; priority is H when the impact is H and the probability at least M, M for
M×M, otherwise L (SQAP §15). "M2 → M3" shows the priority change since v2; v1 is in the SE431 M1 report. The
evidence column states how well the mitigation worked, using project data.

| ID | Risk | P | I | Prio M2 → M3 | Mitigation | Effectiveness evidence at M3 | Owner | Status | Residual |
|---|---|---|---|---|---|---|---|---|---|
| R-01 | Source API limits, token revocation or API changes block collection or the demo | M | H | H → H | fixtures for all tests; per-source limiter with Codeforces 2 s floor; replay for the demo; `GITHUB_TOKEN` | Effective: 839 tests never touch a live API; the demo rehearsal collected a real GitHub profile with a token in 93 s and replayed it with no network in 1.4 s. The unauthenticated limit still blocks a run without a token (seen at M2) | Zain Jamshaid | Mitigated | M: the demo must use a token or replay |
| R-02 | LLM output non-deterministic: flaky tests, replay differs | M | M | M → M | deterministic `RuleBasedClaimProvider` for tests and default; claims stored per run and reused by replay and resume | Effective for tests and replay: every replay test, on fakes and PostgreSQL, reports identical evidence and score; resume reuses stored claims. Not addressed for two fresh runs of one resume with Claude (D18, no prompt cache) | Rabbin Batool | Open (accepted) | L for replay and resume; M for re-runs with Claude |
| R-03 | Identity resolution links different people | M | H | H → H | refuse-to-link threshold (now > 0, VV-AN-04); rationale stored; weakest-link cap; unlinked evidence excluded | Partly effective: BVA and white-box tests prove the threshold and the exclusion work as specified. **Not measured on real people**: the labelled corpus (QR-01) was not collected, so precision is unknown | Ilsa Maryam | Open | M–H until precision is measured |
| R-04 | Concurrent writes or deletes cause duplicates or races | M | M | M → L | deterministic ids, unique keys, `ON CONFLICT DO NOTHING`; shared limiter; per-candidate blob keys (INS-10); `RUN_IN_PROGRESS` guard on resume | Effective: INS-10 race reproduced by a test, then fixed and verified on PostgreSQL and MinIO; limiter reuse across loops and cancellation tested; the repository contract now holds for the fake and PostgreSQL | Zain Jamshaid | Mitigated | L |
| R-05 | Scope creep | L | H | M → L | requirement list as contract; deviations recorded instead of new scope | Effective: no new requirement at M3; D17 and D18 recorded as deviations with justification rather than built | Rabbin Batool | Mitigated | L |
| R-06 | Infrastructure delays (PostgreSQL, MinIO, CI) | L | M | M → L | Docker Compose and CI; MinIO image pinned by digest | Effective: CI green on 150 runs since 2026-11-20; 1 MinIO start-up failure in that period (2026-11-22) before the digest pin | Rabbin Batool | Mitigated | L |
| R-07 | Matching quality of the local embedding is poor | M | M | M → M | aliases first, embeddings only as fallback; `Embedder` port | Not measured: matching quality needs the labelled corpus; NFR-03 speed is met (4.9 ms) | Zain Jamshaid | Open | M |
| R-08 | Uneven contribution; a member cannot explain their module | H | H | H → H | fixed module ownership and code owners; non-author review on every PR; AI usage log reviewed by owners; Q&A preparation | **Materialised at M3.** Non-merge commits after 2026-11-23 on the final build: Zain Jamshaid 34, Ilsa Maryam 11, Rabbin Batool 2. Most M3 quality deliverables were completed by one member in the final pull request (§1). Code-owner approval of the final pull request by Rabbin Batool and Ilsa Maryam is required by branch protection | Zain Jamshaid (Team Lead M3) | Open — materialised | H: each member must still be able to explain their own modules in the Q&A |
| R-09 | History does not show test-first work and independent review | M | H | H → M | branch per change, PR with non-author approval, code owners, merge commits; test-only first commit | Effective since protection: every M3 feature branch starts with a test-only commit (GQM M3.4: 5 of 5); every PR merged since 2026-11-22 had a non-author approval (16 of 16); merge commits 54 of 54. Gaps: 5 PRs were merged by their author after a teammate's approval, and only 2 of 16 closed a linked issue (SCM-07) | Zain Jamshaid | Mitigated | L–M |
| R-10 | Fagan inspection exit criteria not met (meeting with the external inspector) | H | M | M → M | package frozen with a SHA-256 manifest; checklist and pre-review done; placeholders for meeting facts | **Not effective**: the meeting has not been held, so exit criteria X6 and X7 are still open | Zain Jamshaid | Open — materialised | M |

Risks closed at M3: none was removed; R-04, R-05 and R-06 are mitigated with low residual risk and stay in the
register with their evidence (SQAP §15).

## 6. Final audit and CAPA closure

### 6.1 Inspection (M2)

All 12 inspection defects are closed: INS-01..09, 11 and 12 at M2, INS-10 at M3 with a reproducing race test. The
inspection itself is **not complete**: exit criteria X6 (meeting with the external inspector) and X7 (moderator
follow-up sign-off) are still open, and the meeting placeholders in `docs/milestone2/inspection-report.md` are
unfilled. They cannot be closed without holding the meeting; they are retained as open with this justification and
tracked by R-10.

### 6.2 SCM audit (re-run on the final build)

The audit in [`scm-audit.md`](scm-audit.md) was re-run on 2026-12-07 (§5 of that document). Status of its findings:

| ID | Finding | Status | Evidence |
|---|---|---|---|
| SCM-01 | Direct pushes and unreviewed PRs during M2 | Closed: no direct push since 2026-11-20; every PR merged since protection had a non-author approval | `git log --first-parent`, GQM data |
| SCM-02 | `m2-baseline` tags a red commit | Closed: `m3-baseline` tags the merge commit of #95 (`d64b6f0`), tagged after that commit's CI run passed; the run is linked in the SE423 M3 report §5 | CI run 47865994193 |
| SCM-03 | Issue records out of date (#57–#62) | Closed: #57 closed with its PR; #58 and #61 closed; #59, #60 and #62 close with the final PR | `gh issue list` |
| SCM-04 | M2 PRs #76 and #79 open | Closed: #76 is marked merged through the final PR. #79's only commit (`0d5c9ff`) is in `m3-baseline` through the final PR; #79 itself was merged later the same day (`d51bdc4`, no remaining diff) | final PR, #79 |
| SCM-05 | Merged branches are not deleted automatically | **Open**: the repository setting "Automatically delete head branches" must be switched on by the owner in Settings | — |
| SCM-06 (new) | The secret scan covered only new commits, not the full history the SQAP claimed | Closed: manual and weekly full-history scans added; first run scanned 109 commits, no leaks | `secret-scan-full-history.txt` |
| SCM-07 (new) | Only 2 of 16 PRs merged since protection close a linked issue (SQAP §6.1) | Open: the final PR closes its issues; reviewers check the template item from now on | `gh pr list --json closingIssuesReferences` |

### 6.3 Testing and V&V

All M2 black-box defects stay fixed (their cases pass); all M2 and M3 white-box cases pass. The V&V plan's M3 tasks
are done except the QR-01 corpus, the double labelling and κ, the corpus run and the outside reader's review. These
are retained as open: they need consenting volunteers and a person outside the team, which the team did not
arrange in time. Consequence: QR-01 is not verified, and the precision of identity resolution and claim
verification on real people is unknown (R-03, R-07). The pipeline's output therefore stays evidence for a human
reviewer, never an automatic decision, as the M1 proposal states.

### 6.4 GQM

The GQM data was collected again on 2026-12-07 (`docs/records/m3/gqm-metrics.json`) and the report updated
([gqm-report.md](gqm-report.md) §3). Its actions: A1 adopted (defects M3-DEF-01..05 logged as issues), A2 done (#57
closed), A3 done for NFR-03, QR-05 and QR-16, A4 done.

### 6.5 Consistency check

The SQAP (`docs/sqap.md`, version 1.0) was checked against this report, the repository settings and the CI
configuration: tool versions, gates, branch rules, the risk process and the records location match what the
repository does. One mismatch was found and fixed during this check: the SQAP and the SCM audit said every CI run
scans the full history for secrets, but on push and pull-request events the gitleaks action scans only the new
commits. A manual and a weekly full-history scan were added to the workflow, and the first one passed.

## 7. What remains before submission

Done on 2026-12-07: both code owners approved the final pull request (#95), it was merged, and `m3-baseline` was
tagged on its merge commit after that commit's CI run passed. Remaining:

1. Switch on "Automatically delete head branches" in the repository settings (SCM-05).
2. Hold the inspection meeting with the paired team's inspector, or record in the inspection report that it was not
   held (X6, X7).
3. Each member reviews the AI usage log rows for their own work and prepares to explain their modules.
4. Peer evaluations, presentation roles and slides.
