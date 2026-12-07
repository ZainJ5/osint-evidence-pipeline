# Final Test Execution and Coverage Report — Milestone 3 (SE431)

This report records the execution of the black-box and white-box tests designed at M2 (and extended at M3) against
the final build, with the actual results, coverage, the failures seen during M3 and the corrective actions taken.
Every number is copied from a tool output in [`docs/records/m3/`](../records/m3/); nothing is estimated.

## 1. Build under test and environment

| Item | Value |
|---|---|
| Build | `chore/m3-final-integration` at `ee6582a`: `main` (`6efeab1`, which includes #88) plus the open M3 pull requests #76, #79, #84 and #94 (failure injection) and the M3 fixes, all in the final pull request #95. Last commit that changed code or tests: `7de3b0e`. The final pull request was merged on 2026-12-07; its merge commit `d64b6f0`, tagged `m3-baseline`, has the same code, tests and CI configuration, and its CI run 47865994193 passed (839 tests). |
| Local runs | Windows 11, Python 3.11.7, pytest 8.4.2, coverage.py 7.18.0, Ruff 0.17.5, Pylint 4.1.4 |
| CI run | GitHub Actions, Ubuntu, PostgreSQL 16 service, MinIO (`cgr.dev/chainguard/minio` pinned by digest): run [47859890595](https://github.com/ZainJ5/osint-evidence-pipeline/actions/runs/47859890595) on `ee6582a` |
| Integration tests | Run in CI only (they need PostgreSQL and MinIO containers); 28 of 28 passed in the run above |

## 2. Results summary

| Execution | Items | Passed | Failed | Record |
|---|---|---|---|---|
| Black-box, recorded run (`tests/blackbox` + FR-01 cases) | 175 | 175 | 0 | `blackbox-run.txt` |
| Black-box, referenced cases in other suites (BB-*-Rnn) | 52 | 52 | 0 | `blackbox-referenced-run.txt` |
| White-box (`tests/whitebox`, M2 and M3 sets) | 77 | 77 | 0 | `whitebox-coverage.txt` |
| Whole suite without integration, with branch coverage (local) | 811 | 811 | 0 | `coverage-full.txt` |
| Whole suite with integration (CI) | 839 | 839 | 0 | `ci-run.txt` |
| Stress tests in CI (VV-AN-01: 20 runs required) | 150 green CI runs since 2026-11-20 | all | 0 stress failures | `stress-ci-runs.txt` |
| NFR-03 performance (20 timed searches) | 2 | 2 after the fix (1 failed before) | 0 | `performance.txt` |
| Static analysis | Ruff 0 findings, format clean (149 files), Pylint 10.00/10, max V(G) 7 | — | — | `static-analysis/` |
| Secret scan of the full history | 109 commits | no leaks | — | `secret-scan-full-history.txt` |

**Coverage of `pipeline.core`** (the core business logic; CI gate 60 %):

| Measure | Value | Source |
|---|---|---|
| Statements | 1,709, 16 missed | `coverage-full.txt` |
| Branches | 396, 11 partial | `coverage-full.txt` |
| Line and branch coverage (local, `--cov-branch`) | **99 %** | `coverage-full.txt` |
| Line coverage in CI (all 839 tests) | **99.06 %** | `ci-run.txt` |

Eight files are below 100 %; the lowest is `queries.py` at 91 % (the read side for the web UI: lines 87, 162–163,
186→188, 211, 221). While writing this report the coverage listing showed that the rate limiter's release-on-cancel
path (`rate_limiter.py:48–50`) had no test. A test was added (`7de3b0e`); it fails with a timeout when the release is
removed, and the file is now at 100 %.

## 3. Black-box execution

Design: [`docs/milestone2/blackbox-test-design.md`](../milestone2/blackbox-test-design.md) (equivalence partitioning
and boundary value analysis). Commands:

```
python -m pytest tests/blackbox tests/unit/collection/test_candidate_input.py -q -rA   -> 175 passed, 1 warning in 10.04s
python -m pytest <the 52 node ids of the referenced cases> -q -rA                      -> 52 passed, 1 warning in 6.00s
```

The warning is a third-party `StarletteDeprecationWarning` from `fastapi.testclient`.

| Requirement | Test IDs | Executed | Passed | Failed |
|---|---|---|---|---|
| FR-01 | BB-FR01-01..16, 25..36 | 28 | 28 | 0 |
| FR-05 | BB-FR05-01..34, BB-FR01-17..20, BB-FR05-R01..R11 | 49 | 49 | 0 |
| FR-07 | BB-FR07-01..03 | 3 | 3 | 0 |
| FR-09 | BB-FR09-01..10, BB-FR01-21..24, BB-FR01-37, BB-FR09-R01..R09 | 24 | 24 | 0 |
| FR-10 | BB-FR10-01..23, BB-FR10-R01..R06 | 29 | 29 | 0 |
| FR-12 | BB-FR12-01..16, BB-FR12-R01..R12 | 28 | 28 | 0 |
| FR-13 | BB-FR13-01..17, BB-FR13-R01..R07 | 24 | 24 | 0 |
| FR-14 | BB-FR14-01..04, BB-FR14-R01..R02 | 6 | 6 | 0 |
| FR-15 | BB-FR15-01..13, BB-FR15-R01..R02 | 15 | 15 | 0 |
| NFR-02 / QR-04 | BB-NFR02-01..05, BB-NFR02-R01..R03 | 8 | 8 | 0 |
| NFR-03 | BB-NFR03-01..07 | 7 | 7 | 0 |
| **Total** | | **221 IDs (227 pytest items)** | **221** | **0** |

**Compared with M2.** At M2 the recorded run was 164 passed and 6 strict expected failures, one per open black-box
defect (BB-DEF-01..04). All four defects were fixed during M2 and their six cases now pass with the markers removed.
Five cases were added: BB-NFR03-04..07 (upper boundary and type of `max_repos`, with the BB-DEF-03 fix) and BB-FR01-37
(`link_threshold = 0.01`). One expected result changed: BB-FR01-22 (`link_threshold = 0`) is now *rejected*, because
the M3 requirement review decided that a threshold of 0 would link an account with no matching signal (VV-AN-04). Its
test failed on the test-only commit `a3116ad` ("DID NOT RAISE") and passes after `65aa460` (`red-runs.txt`).

## 4. White-box execution

Designs: [`docs/milestone2/whitebox-test-design.md`](../milestone2/whitebox-test-design.md) (functions 1–4) and
[`whitebox-test-design-m3.md`](whitebox-test-design-m3.md) (functions 6–10, added at M3). Command:
`python -m pytest tests/whitebox -v --cov=pipeline/core --cov-branch` → **77 passed** (34 M2 items, 43 M3 items).

Per-function branch coverage achieved by the white-box tests alone (coverage.py JSON report, function summaries):

| # | Function | V(G) | Basis paths | Test IDs | Branches | Branch coverage | Req |
|---|---|---|---|---|---|---|---|
| 1 | `Collector._fetch` | 6 | 5 feasible (1 infeasible, explained) | WB-COL-01..07 | 8 | 100 % | FR-05 |
| 2 | `IdentityResolver.resolve` | 4 | 4 | WB-IDN-01..04 | 6 | 100 % | FR-08 |
| 2 | `IdentityResolver._link` | 3 | 3 | WB-IDN-05..07 | 4 | 100 % | FR-09 |
| 3 | `SkillClaimRule.verify` | 4 | 4 | WB-SCO-01..06 | 4 | 100 % | FR-12 |
| 4 | `_validated` | 4 | 4 | WB-SCO-07..11 | 6 | 100 % | FR-13 |
| 6 | `CandidateInput.__post_init__` | 7 | 7 | WB-INP-01..11 | 12 | 100 % | FR-01 |
| 7 | `JobRequirementInput.__post_init__` | 4 | 4 | WB-INP-12..18 | 6 | 100 % | FR-10 |
| 8 | `_check_number` | 3 | 3 | WB-INP-19..25 | 4 | 100 % | FR-05, FR-09 |
| 9 | `RatingClaimRule.verify` | 4 | 4 | WB-SCO-12..19 | 6 | 100 % | FR-12 |
| 10 | `PipelineRun.resume` | 5 | 5 | WB-REC-01..07 | 6 | 100 % | QR-05 |

Every basis-path set was checked for linear independence (rank of the edge vectors equals V(G)). No white-box test
failed at M3. The M2 white-box anomaly WB-OBS-02 is closed by VV-AN-04; WB-OBS-01 was closed at M2 by
`Collector._fetch` raising `NO_ATTEMPT` instead of `raise None` (VV-AN-02, PR #73).

## 5. Other test levels on the final build

| Level | Items | Result | What it shows |
|---|---|---|---|
| Unit (`tests/unit`) | 538 | all passed | module behaviour, written test-first per module |
| System (`tests/system`) | 49 | all passed | whole pipeline through the REST API, failure injection, QR-05 recovery, QR-16 schema |
| Integration (`tests/integration`) | 28 | all passed in CI | real PostgreSQL 16 and MinIO: migrations 001–003, repositories, the shared repository contract, tamper detection, INS-10 race, resume after a restart |
| Stress (`tests/stress`) | 3 | all passed, in every CI run | 20 concurrent candidates under per-source rate limits; NFR-03 timings |

New test sets executed for the first time at M3:

| Test set | Requirement | Result before the fix | Result on the final build |
|---|---|---|---|
| `tests/stress/test_nfr03_performance.py` | NFR-03 / QR-07 | search median 1,786 ms (> 300 ms): **failed** | median 4.9 ms: passed |
| `tests/system/test_recovery.py`, `test_run_stopped_during_extraction_resumes_after_a_restart_on_real_storage` | QR-05 / NFR-07 | 5 of 5 **failed** (`PipelineRun` had no `resume`) | passed; resume makes 0 fetches and gives the same evidence and score; replay identical |
| `tests/system/test_api_schema.py` | QR-16 / FR-15 | 3 of 3 **failed** (empty schemas, no `ErrorOut`, 502 not declared) | 4 of 4 passed (one more test added with the fix); every endpoint and status checked |
| `tests/repository_contract.py` on PostgreSQL | LSP of `Repository` (NFR-04) | in-memory fake overwrote where PostgreSQL keeps the first row | passed for both implementations |
| `tests/unit/snapshot/test_ins10_delete_freeze_race.py` and the integration race test | FR-16, INS-10 | 2 of 2 **failed** (`snapshot blob missing`) | passed |
| `tests/system/test_failure_injection.py` | robustness (F2, F3) | passed on the existing code (they verify behaviour) | passed |
| `tests/system/test_pipeline_injection.py`, `tests/unit/core/test_pipeline_repository_map.py` | refactorings S1, S2 | failed before each refactoring | passed |

## 6. Failures, defects and corrective actions during M3

Every defect found at M3 is a GitHub issue with the `defect` label (GQM action A1). Severity follows SQAP §8.1, where
a requirement that is not met is High.

| ID (issue) | Found by | Sev. | Failure observed | Root cause | Corrective action | Verification | Status |
|---|---|---|---|---|---|---|---|
| M3-DEF-01 (#89) | NFR-03 test | High | top-10 search over 10,000 vectors: median 1,786 ms | one Python loop per vector, norms recomputed per query | NumPy matrix product, cached matrix and norms (`64fee24`) | same test: 4.9 ms median | Fixed, closes with the final PR |
| M3-DEF-02 (#90) | QR-05 test | High | a run stopped after freezing its snapshots stays `running`; it cannot be finished without fetching again | no record of a finished collection, no resume operation | `runs.collected_at` (migration 003), `PipelineRun.resume`, `POST /runs/{id}/resume` (`a20392a`) | `test_recovery.py` (5), integration restart test, WB-REC-01..07 | Fixed, closes with the final PR |
| M3-DEF-03 (#91) | QR-16 test | High | 6 of 10 endpoints published an empty schema; report 404 and request errors used `{"detail": ...}` | response models only on 3 endpoints; FastAPI default error handlers | `schemas.py` response models, `ErrorOut` on every declared error, request-error handler (`06d9731`) | `test_api_schema.py` (4) | Fixed, closes with the final PR |
| M3-DEF-04 (#92) | repository contract on PostgreSQL | Medium | the in-memory fake replaced an existing row; PostgreSQL keeps the first | the fake was written as a dictionary assignment | insert-only fake, upsert only where the table upserts (`0abc322`); INS-06 test made explicit (`9c5d09f`) | contract on both implementations; mode-match test | Fixed, closes with the final PR |
| M3-DEF-05 (#93) | limiter test (`0cc7a51`) | Low | reusing a limiter from a second event loop raised "bound to a different event loop" | semaphore and lock created once in `__init__` | one pair per running loop (`ffda101`, PR #83) | 14 limiter tests | Closed |
| INS-10 (#48) | M2 inspection | Low | delete of one candidate could remove a blob another candidate had just frozen | content-addressed keys shared across candidates | per-candidate keys (`b62a1ce`, decision D19) | unit and integration race tests | Fixed, closes with the final PR |

**Test failures that were not product defects.**

| When | Failure | Cause | Action |
|---|---|---|---|
| CI run 47849640030 (`9c5d09f`) | 2 repository-contract unit tests failed | the fake's change (`fakes.py`) was not in the commit that changed its tests | committed in `0abc322`; preventive: check `git status` before each commit |
| same run | `test_eraser_keeps_a_key_shared_with_another_candidate_before_ins10` (integration) | the test's two legacy rows broke the unique key `(run_id, endpoint, sha256)` | test data fixed in `e105c12` |
| 15 CI runs on 7 branches (2026-11-22 to 2026-12-07) | Ruff lint or format | unsorted imports, trailing whitespace, missing final newline, one file saved in the wrong encoding | fixed on each branch before merge; the pre-commit hook (CAPA-SA-4) now runs the same checks locally |
| CI run 45038105320 (2026-11-22) | the "Start MinIO" step failed | not shown in the archived log | later runs on the branch were green; the image is now pinned by digest |

## 7. Traceability of the executed tests

Every executed black-box and white-box case carries its requirement ID (sections 3 and 4). The full mapping from
each FR, NFR and QR to its implementation, tests and verification status is RTM v3 in the
[SE431 M3 report](SE431_M3_report.md) §3. Summary: 15 of 15 Must functional requirements have at least one passing
automated test on the final build (QR-02).

## 8. Not executed

| Planned test (V&V plan §9) | Status | Effect |
|---|---|---|
| QR-01 labelled corpus of 10 consenting profiles, double labelling and κ, confusion matrix | **Not executed**: no consent forms were collected | The accuracy of identity resolution and claim verification on real profiles is not measured; QR-01 stays open (risk R-03) |
| Demonstration with consenting candidates and an outside reader's review of the report | Demo rehearsed on one public profile (`demo.md`); outside review **not done** | QR-03's understandability by a recruiter is not independently confirmed |
