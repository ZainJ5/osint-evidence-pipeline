# SE423 Software Construction — Milestone 3 Report

**Project:** OSINT Evidence Pipeline (public developer-profile collection, snapshotting, identity resolution and
explainable evidence scoring)
**Team:** Zain Jamshaid (M1 Source Collection, M4 Semantic Matching; Team Lead / Integrator for M3) · Rabbin Batool
(M2 Snapshot Store & Evidence Extraction, interface layer, persistence & CI) · Ilsa Maryam (M3 Identity Resolution,
M5 Claim Verification & Scoring)
**Repository:** https://github.com/ZainJ5/osint-evidence-pipeline · **Baseline:** tag `m3-baseline`
**Requirement identifiers** (FR / NFR / QR) refer to `docs/requirements.md`. The M2 report
(`docs/milestone2/SE423_M2_report.md`) describes the architecture, the patterns and the deviations D1–D16 in detail.
This report records what changed at M3 and the final evidence, and refers back to M2 instead of repeating it.

**How the numbers were measured.** All figures come from tool output, not estimates. They were measured on the
final build: the final pull request from `chore/m3-final-integration` at `ee6582a`, which is `main` (with #81–#83 and
#85–#88 merged) plus #76, #79, #84, #94 (failure injection) and the remaining M3 fixes. Local runs: Windows 11,
Python 3.11. The integration tests ran in CI against PostgreSQL 16 and MinIO (run
[47859890595](https://github.com/ZainJ5/osint-evidence-pipeline/actions/runs/47859890595)). Raw outputs:
`docs/records/m3/`. `m3-baseline` tags the merge commit of #95 (`d64b6f0`), which has the same code, tests and CI
configuration as `ee6582a`; its own CI run is linked in §5.

---

## 1. Final system completeness and correctness (20)

### 1.1 Modules

All five planned modules are implemented and run as one pipeline behind the REST API and the web UI. The M2 table of
stages and requirements (M2 report §1.1) is unchanged; M3 completed the open items in §1.3.

| Module | Owner | Requirements | Package |
|---|---|---|---|
| M1 Source Collection | Zain Jamshaid | FR-02..FR-05, NFR-01 | `pipeline/core/collection/` |
| M2 Snapshot Store & Evidence Extraction | Rabbin Batool | FR-06, FR-07, FR-14, FR-16 | `pipeline/core/snapshot/` |
| M3 Identity Resolution | Ilsa Maryam | FR-08, FR-09 | `pipeline/core/identity/` |
| M4 Semantic Matching | Zain Jamshaid | FR-10, NFR-03 | `pipeline/core/matching/` |
| M5 Claim Verification & Scoring | Ilsa Maryam | FR-11..FR-13 | `pipeline/core/scoring/` |
| Orchestrator, REST API, persistence, UI | Rabbin Batool (API, persistence, CI), Ilsa Maryam (UI) | FR-01, FR-15 | `pipeline/core/pipeline.py`, `pipeline/interface/`, `pipeline/adapters/`, `ui/` |

### 1.2 Section 3.1 minimum requirements

| Requirement (guidelines §3.1) | Where it is met | Evidence |
|---|---|---|
| At least 4 functional modules with real business logic | 5 modules (§1.1) | 839 tests across all modules (§2) |
| OOD with SOLID, justified | M2 report §5.1; M3 changes in §6.2 | LSP contract test (PR #82), DIP refactoring S2 |
| At least 3 patterns, one creational, one structural or behavioural | Factory Method (creational), Adapter (structural), Strategy and Observer (behavioural) | M2 report §2; all still in place (§6.1) |
| Concurrent or asynchronous operation with a thread-safety strategy | `asyncio` fan-out collection, shared per-source rate limiter, extraction worker pool | §4; M2 report §4.1 |
| Defensive programming, structured exceptions across boundaries | Validation at `inputs.py` and the API; `PipelineError` hierarchy with stable codes | M2 report §3; failure-injection tests (§4.3) |
| Persistent data layer with a schema | PostgreSQL 16 (`migrations/001_initial.sql`, `002_ui_support.sql`, `003_run_collected_at.sql`) and MinIO for snapshot bytes | 28 integration tests on real PostgreSQL and MinIO, all passing in CI |
| TDD suite, at least 60 % of core logic, red-green history | 99 % line and branch coverage of `pipeline.core` | §2 |
| Hosted Git repository with attributable history | GitHub, one branch per change, merged by pull request with merge commits | §5.2, `docs/milestone3/scm-audit.md` |
| CI building and testing on push | GitHub Actions `.github/workflows/ci.yml` | §5 |

### 1.3 Open M2 items and how M3 closed them

The M2 report §8 listed what M3 had to do. Every row is either done or kept as a documented deviation.

| M2 item | M3 result | Evidence |
|---|---|---|
| Limiters bind to one event loop (M2 §4.3) | **Done.** One semaphore and lock per running loop | PR #83, §4.1 |
| NFR-03 benchmark (top-k over 10,000 vectors < 300 ms) | **Done, and it found a defect.** The search took a median of 1,786 ms; after the fix 4.9 ms | PR #84, §3 (S4), `docs/records/m3/performance.txt` |
| Repository LSP gap (in-memory overwrite vs PostgreSQL `DO NOTHING`) | **Done.** Shared contract test (PR #82); run against PostgreSQL too, it confirmed the gap (M3-DEF-04), and the fake is now insert-only like the tables | PR #82, final PR, §6.2 |
| Code smell S1 (type-name switch) | **Done** | PR #81, §3 |
| Code smell S2 (constructor builds its collaborators) | **Done** for the matcher and verifier | PR #88, §3 |
| Live demo | **Done.** Script rehearsed end-to-end on real storage and the real GitHub API | `docs/milestone3/demo.md` |
| pgvector index and a local sentence-embedding model (D5) | **Not adopted; deviation kept (D17).** | §6.3 |
| Labelled 10-profile corpus for QR-01 | **Not done**: no consenting volunteers were recruited | SE431 M3 report §6.3 |
| QR-05 restart test (M2 RTM: "Partial") | **Done, and it found a defect** (M3-DEF-02): a stopped run could not be finished. `PipelineRun.resume` and `POST /runs/{id}/resume` added | §4.3 F6, `tests/system/test_recovery.py` |
| QR-16 response-schema validation (M2 RTM: "Partial") | **Done, and it found a defect** (M3-DEF-03): 6 endpoints published empty schemas and two error shapes existed | `tests/system/test_api_schema.py`, `pipeline/interface/schemas.py` |
| INS-10 delete vs freeze race (deferred from M2) | **Done**: per-candidate blob keys (D19) | §4.4 |
| Prompt-hash cache for `ClaudeClaimProvider` re-runs (D4) | **Not adopted; deviation kept (D18).** | §6.3 |
| `RunRecord.replay_of` unused | Unchanged: replay writes nothing and returns its result (D10) | §6.3 |

### 1.4 End-to-end run on the final build

Rehearsed on 2026-12-07 with `docker compose up`, the migrations and `uvicorn`, against the real GitHub API:

| Step | Result |
|---|---|
| `POST /runs` for a real public GitHub profile, 4 required skills | `done`, total score 62.92, 93 s |
| `GET /runs/{id}/report` | 200 |
| `POST /runs/{id}/replay` | `evidence_identical: true`, `score_identical: true`, 1.4 s, no network |
| `DELETE /candidates/{id}`, then `GET /runs/{id}/report` | 204, then 404 |

---

## 2. TDD test suite and coverage (15)

### 2.1 Measured results

```
pytest --ignore=tests/integration --cov=pipeline/core --cov-branch  ->  811 passed            (local)
pytest --cov=pipeline/core  (CI, with PostgreSQL 16 and MinIO)       ->  839 passed            (run 47859890595)
TOTAL  1709 statements, 16 missed; 396 branches, 11 partial          ->  99 %   (gate in CI: 60 %)
```

| Level | Tests | Level | Tests |
|---|---|---|---|
| Unit: collection | 135 | Black-box (EP/BVA) | 144 |
| Unit: adapters | 109 | System (pipeline, API, failure injection, recovery, schema) | 49 |
| Unit: scoring | 93 | White-box (basis paths) | 77 |
| Unit: matching | 75 | Integration (real PostgreSQL and MinIO) | 28 |
| Unit: identity | 71 | Stress (concurrency, NFR-03) | 3 |
| Unit: snapshot | 37 | Unit: core | 18 |
| **Total** | **839** | | |

### 2.2 Relevance and effectiveness, not only the percentage

Coverage was already 99 % at M2, so it no longer shows where tests are missing. The M3 results show what does:

- **A requirement test found a defect that coverage could not.** `vector_index.py` had 100 % coverage at M2, yet the
  new NFR-03 test failed: a median of 1,786 ms against a 300 ms budget (§3, S4). No earlier test measured time.
- **A reproducing test proved the M2 caveat was real** before it was fixed: reusing one limiter across two
  `asyncio.run` calls failed with "is bound to a different event loop" (PR #83).
- **Specification-based tests find what unit tests miss.** At M2 the black-box EP/BVA tests found 4 input-validation
  defects (BB-DEF-01..04) in code that already had full line coverage.
- **Each new quality-requirement test found a defect.** The QR-05 recovery test showed that a stopped run could never
  be finished (M3-DEF-02); the QR-16 schema test showed 6 endpoints with an empty published schema and two error
  shapes (M3-DEF-03). Running the shared repository contract against PostgreSQL showed the in-memory fake overwrote
  rows that PostgreSQL keeps (M3-DEF-04), so tests on the fake could pass on behaviour production does not have.
- **The coverage listing still helps when read line by line.** It showed that the rate limiter's release-on-cancel
  path had no test; the new test fails with a timeout when the release is removed.

### 2.3 Red-green-refactor history at M3

Every M3 branch starts with a commit that changes only tests; where the test reproduces a defect or a smell, it fails
before the next commit and passes after it. Branches are merged with merge commits, so these commits stay on `main`
(§5.2).

| PR | Author | Red (tests only) | Green / refactor |
|---|---|---|---|
| #81 S1 | Ilsa Maryam | `141fb24` Add failing test for S1: repository lookup by type | `f94057b` replace type-name switch with explicit type map; `4ae66ec` formatting |
| #88 S2 | Ilsa Maryam | `9185eec` Add failing test for S2: matcher and verifier can be injected | `5236bb3` let `PipelineRun` accept an injected matcher and verifier |
| Failure injection | Ilsa Maryam | `c3df2f1` failure-injection tests (they pass on the existing code: they verify behaviour, see §4.3) | — |
| #82 | Rabbin Batool | `01c65c5` shared repository contract test | — (follow-up in the final PR: `ab8b26e` runs it on PostgreSQL, `0abc322` makes the fake insert-only) |
| #83 | Zain Jamshaid | `0cc7a51` Add failing test for rate limiter reuse across event loops (1 failed, 13 passed) | `ffda101` one semaphore and lock per running event loop (14 passed) |
| #84 | Zain Jamshaid | `95eaccd` Add failing NFR-03 tests (search median 1,786 ms) | `64fee24` NumPy matrix product (4.9 ms); `0a408c8` 20 timed searches as the V&V plan requires |
| #76 | Zain Jamshaid | — (behaviour-preserving removal; the existing claim tests were moved to the remaining provider and still pass) | `63a8f3f` Remove `FakeLLMProvider` and unused `OfflineHttpClient` |
| Final PR: INS-10 | Zain Jamshaid | `0331e1b` failing race tests (2 failed: "snapshot blob missing") | `b62a1ce` per-candidate blob keys |
| Final PR: QR-16 | Zain Jamshaid | `91ef9db` failing schema test (3 failed) | `06d9731` response models and one error shape |
| Final PR: QR-05 | Zain Jamshaid | `e257a8e` failing recovery tests (5 failed: no `resume`) | `a20392a` resume from frozen snapshots; `9536852` restart test on PostgreSQL and MinIO |
| Final PR: VV-AN-04 | Zain Jamshaid | `a3116ad` BB-FR01-22 expects rejection (1 failed) | `65aa460` reject a threshold of 0 |

The red results of the final-PR rows are reproduced from the test-only commits in `docs/records/m3/red-runs.txt`.

---

## 3. Refactoring and code-smell remediation (15)

Four smells were identified, corrected and checked against the full test suite. The first two were named in the M2
report §8; S3 and S4 were found during M3.

### S1 — Hidden type switch (Ilsa Maryam, PR #81)

**Smell.** `PipelineRun._repository_for` chose a repository by the class name as a string, so renaming a model class
broke persistence silently, and an unknown type raised a bare `KeyError`.

```python
# Before
def _repository_for(self, item) -> Repository:
    names = {
        "EvidenceNode": "evidence_nodes",
        "AccountLink": "source_accounts",
        "Claim": "claims",
        "Verdict": "verdicts",
        "ScoreReport": "score_reports",
    }
    return getattr(self._repos, names[type(item).__name__])


# After: an explicit map keyed by the class, built once in __init__
self._result_repos = {
    EvidenceNode: repos.evidence_nodes,
    AccountLink: repos.source_accounts,
    Claim: repos.claims,
    Verdict: repos.verdicts,
    ScoreReport: repos.score_reports,
}


def _repository_for_type(self, cls: type) -> Repository:
    try:
        return self._result_repos[cls]
    except KeyError as exc:
        raise PipelineError(
            f"no repository registered for {cls.__name__}", code="UNKNOWN_RESULT_TYPE", context={"type": cls.__name__}
        ) from exc
```

**Behaviour kept.** `tests/unit/core/test_pipeline_repository_map.py` (new) plus the existing system and
integration tests that persist every result type.

### S2 — Constructor builds its own collaborators (Ilsa Maryam, PR #88)

**Smell.** `PipelineRun.__init__` constructed the requirement matcher and the claim verifier itself, so they could
not be replaced without editing the orchestrator (a partial DIP violation noted in M2 §5.1).

```python
# Before
self._matcher = RequirementMatcher(normalizer, embedder)
self._verifier = ClaimVerifier(default_rules(normalizer))

# After: injectable (keyword-only), with the standard objects as defaults
def __init__(self, ..., scoring=None, *, matcher: RequirementMatcher | None = None, verifier: ClaimVerifier | None = None):
    self._matcher = matcher or RequirementMatcher(normalizer, embedder)
    self._verifier = verifier or ClaimVerifier(default_rules(normalizer))
```

**Behaviour kept.** `tests/system/test_pipeline_injection.py` (new) checks that injected objects are used; the
default path is covered by every existing system test.

### S3 — Duplicated code and dead code (Zain Jamshaid, PR #76)

**Smell.** Two deterministic claim extractors existed: `FakeLLMProvider` in `adapters/fakes.py` (4 regular
expressions) and `RuleBasedClaimProvider` in `adapters/rule_claims.py` (the full extractor used in production). The
weaker copy was reachable only through an `except ImportError` fallback in `composition.py` that cannot fire, because
`rule_claims` is part of the same package. The tests used the weaker copy, so they did not test the extractor the
system actually runs. `OfflineHttpClient` was not used anywhere.

```python
# Before (composition.py)
try:
    from pipeline.adapters.rule_claims import RuleBasedClaimProvider

    return RuleBasedClaimProvider()
except ImportError:
    return FakeLLMProvider()

# After
from pipeline.adapters.rule_claims import RuleBasedClaimProvider

return RuleBasedClaimProvider()
```

**Behaviour kept.** 95 lines deleted, 19 added. The tests that used `FakeLLMProvider` now use `RuleBasedClaimProvider`, so they
exercise the production extractor; the full suite passes.

### S4 — Repeated work inside a loop (Zain Jamshaid, PR #84)

**Smell.** `InMemoryVectorIndex.search` scored vectors one at a time in Python and recomputed the norm of every stored
vector on every query. It was correct but did O(n·d) interpreted work per search, and it failed NFR-03.

```python
# Before: per query, per vector
scored = [(node_id, _cosine(query, vector)) for node_id, vector in self._vectors.items()]
# _cosine recomputes both norms with Python sums on every call

# After: vectors stored as arrays at upsert; matrix and norms built once per change; one matrix product per query
ids, matrix, norms = self._matrix(len(query))
dots, denominators = matrix @ q, norms * np.linalg.norm(q)
scores = np.divide(dots, denominators, out=np.zeros_like(dots), where=denominators != 0)
order = np.argsort(-scores, kind="stable")[: max(k, 0)]  # ids are sorted, so ties keep id order
```

**Behaviour kept.** The 73 existing matching unit tests (ordering, ties, zero vectors, dimension errors) pass
unchanged; two were added (mixed dimensions, search after upsert). Measured, 20 searches of 10,000 × 384 vectors:

| | Median | Max | NFR-03 (< 300 ms) |
|---|---|---|---|
| Before | 1,786 ms | 2,434 ms | failed |
| After | 4.9 ms | 72 ms (first search, builds the matrix) | met |

---

## 4. Concurrency correctness and robustness (10)

### 4.1 Rate limiter across event loops (PR #83)

`RateLimiter` used to create its `asyncio.Semaphore` and `asyncio.Lock` in `__init__`; they bind to the first loop
that waits on them, so a limiter reused from a second loop failed. It now keeps one `(Semaphore, Lock)` pair per
running loop in a `weakref.WeakKeyDictionary`, created on first use, so a finished loop's pair is collected with it.
`_last_start` stays shared, so the minimum gap between calls to a source holds across loops too (NFR-01 is a rate per
source, not per loop). Test: `test_limiter_can_be_reused_across_event_loops`.

### 4.2 Tests for races and deadlocks

| Concern | Test | Assertion |
|---|---|---|
| Rate-limit violations under load | `tests/stress/test_collection_stress.py` | 20 candidates × 3 sources through one runner: no gap between limiter grants below 75 % of the interval, all results complete, sources overlap in time |
| Bound on requests in flight | `test_in_flight_requests_never_exceed_bound` | never more than `max_concurrent` at once |
| Two coroutines passing the gap together | `test_concurrent_callers_are_spaced_by_interval` (fake clock) | exact spacing |
| Limiter shared by concurrent runs (INS-01) | `test_runner_reuses_one_limiter_per_source_across_runs` | one limiter per source |
| Deterministic output whatever the scheduling | extractor worker-pool tests | results sorted by a fixed key |
| Idempotent concurrent writes | `test_freeze_is_idempotent_in_postgres` | second freeze returns the existing row |
| Collection time with 50 repositories | `test_fifty_repository_candidate_is_collected_within_five_minutes` | 106 fetches at 1 s each finish in 106 s of virtual time (budget 300 s) |
| A request cancelled while waiting for its turn | `test_a_caller_cancelled_while_waiting_for_its_turn_gives_its_slot_back` | the slot is released, so the next request is not blocked; fails with a timeout if the release is removed |
| Delete of one candidate racing a freeze for another (INS-10) | `test_ins10_delete_freeze_race.py`; `test_ins10_freeze_racing_the_eraser_keeps_the_other_candidates_blob` (PostgreSQL, MinIO) | the other candidate's snapshot stays loadable |
| The same run resumed twice at once | `test_a_run_still_in_progress_in_this_process_is_not_resumed_twice` | the second call gets `RUN_IN_PROGRESS`; the run finishes once |

Deadlocks: the limiter takes its lock only around the start-time check and never while holding another lock; the
semaphore is released in `__aexit__` and also when the wait is cancelled (`except BaseException: release; raise`,
tested since M3).

### 4.3 Injected failure scenarios

| # | Failure injected | Expected behaviour | Test |
|---|---|---|---|
| F1 | A source returns 404, 503, a timeout, a network error, invalid JSON or the wrong shape | That source fails with `CollectionError`; the others finish; the run is `partial`, not crashed | `tests/unit/collection/test_collector_contract.py` (30 cases), `test_collection_runner.py` |
| F2 | The LLM returns output that is not `{"claims": [...]}` | Run ends `failed` with code `LLM_BAD_OUTPUT`, `finished_at` set, no score report stored | `tests/system/test_failure_injection.py::test_unusable_llm_output_fails_the_run_with_a_stable_error_code` |
| F3 | Two runs at the same time, one of them fails | The other completes and is stored; statuses are `done` and `failed` | `test_concurrent_runs_one_failing_does_not_disturb_the_other` |
| F4 | A stored snapshot is tampered with | Read fails with `HASH_MISMATCH`; nothing is scored from it | `tests/integration/test_minio.py::test_tampered_blob_in_minio_raises_snapshot_error` |
| F5 | An unexpected exception in a stage | Run is marked `failed` with `UNEXPECTED_ERROR` and the exception is re-raised, never left `running` (INS-04) | `test_ins04_unexpected_error_marks_the_run_failed` |
| F6 | The process is stopped during extraction (QR-05) | The run stays `running` with its snapshots frozen; after a restart `POST /runs/{id}/resume` finishes it from the snapshots with 0 fetches, the same evidence and score, and replay is identical | `tests/system/test_recovery.py`; `test_run_stopped_during_extraction_resumes_after_a_restart_on_real_storage` (PostgreSQL, MinIO) |

### 4.4 INS-10 closed

INS-10 (Low, from the M2 inspection): when a candidate was deleted while another run froze the same
content-addressed blob, the blob could be deleted under the new row. A test reproduced it (`0331e1b`: 2 failed,
"snapshot blob missing"). Fix (D19): object keys are per candidate, `snapshots/{candidate_id}/{source}/{sha256}`, so
one candidate's delete can never touch another candidate's blob. The eraser keeps its check for keys shared before
the fix (`test_eraser_keeps_a_key_shared_with_another_candidate_before_ins10`).

---

## 5. CI/build pipeline (10)

### 5.1 What runs on every push and pull request

`.github/workflows/ci.yml`, one job `test` on Ubuntu with PostgreSQL 16 as a service and MinIO started with
`docker run`: secret scan (gitleaks, full history) → install → `ruff check` → `ruff format --check` → Pylint
(`--fail-under=9.9`) → dependency direction (QR-09: `pipeline/core` must not import adapters or interface) → migrate
→ `pytest` with branch coverage and the 60 % gate → coverage artifact. `main` requires this job to pass and the
branch to be up to date before merging.

### 5.2 Evidence from real runs

GitHub Actions history, read with `gh run list` on 2026-12-07:

| Period | Runs | Success | Failure |
|---|---|---|---|
| Before PR #72 (workflow was invalid YAML, issue #57) | every run | 0 | all, at parse time |
| Since PR #72 was merged (2026-11-22 18:31 UTC) to 2026-12-07 | 122 completed | 107 | 15 |

The failures since PR #72 are the gates working: 14 Ruff lint or format failures (unsorted imports, trailing
whitespace, missing final newline, one file saved in the wrong encoding) on the S1, S2, failure-injection,
repository-contract, SE423-report and AI-log branches, each fixed in a later commit before merging; and 1 test failure
on the final integration branch (`9c5d09f`: a changed file left out of a commit and a test-data clash, fixed in
`0abc322` and `e105c12`). Since branch protection, no change has reached `main` without a green run. The final build
is green: run [47859890595](https://github.com/ZainJ5/osint-evidence-pipeline/actions/runs/47859890595) (all gates,
839 tests, 99.06 % line coverage). A manual or weekly run also scans the full history for secrets (run 47857788604,
109 commits, no leaks). The baseline: `m3-baseline` tags the merge commit of #95 (`d64b6f0`), whose own CI run
[47865994193](https://github.com/ZainJ5/osint-evidence-pipeline/actions/runs/47865994193) passed every gate (839 tests, 99.06 % line coverage, Pylint
10.00, no leaks, migrations 001–003 applied).

---

## 6. Architecture, SOLID and pattern integrity (10)

### 6.1 Patterns in the final system

| Pattern | Kind | Where | Changed at M3 |
|---|---|---|---|
| Factory Method with a registry | Creational | `CollectorFactory` | No |
| Adapter | Structural | `HttpAdapter`, `PostgresRepository`, `MinioBlobStore`, `ClaudeClaimProvider` | No |
| Strategy | Behavioural | `MatchSignal`, `VerificationRule`, `ScoringStrategy` | No; S2 lets the verifier with its rules be injected |
| Observer | Behavioural | `RunObserver` | No |
| Template Method | Behavioural | `Collector.collect()` → `_collect()` (D11) | No |

### 6.2 SOLID changes at M3

| Principle | M3 change |
|---|---|
| SRP | S1 moved type-to-repository knowledge into one table built at construction |
| OCP | S1: a new result type is one entry in the map, not a new string |
| LSP | PR #82 adds a shared contract (`get`, `add`, idempotent `add`, `list_by` with and without filters) that every `Repository` must pass; the final PR runs it on PostgreSQL as well, which exposed and fixed M3-DEF-04 |
| ISP | Unchanged (M2 §5.1). S3 removed `OfflineHttpClient`, an unused implementation of `HttpClient` |
| DIP | S2: the matcher and the verifier are injected; the composition root (`build_pipeline`) stays the only place that picks concrete adapters |

### 6.3 Deviations decided at M3

| # | Plan | Final | Justification |
|---|---|---|---|
| D17 | pgvector index and a local sentence-embedding model (D5) | `InMemoryVectorIndex` (NumPy) and `HashingEmbedder` | NFR-03 is met in memory with a wide margin (4.9 ms median against 300 ms for 10,000 vectors), and the index is rebuilt from stored evidence nodes, so it needs no separate persistence. Skills are matched first through the alias table (FR-10); embeddings are only the fallback, so a heavier model would add a large dependency and CI time for a small part of the score. The `Embedder` port allows a model to be added later without changing the matcher. The matching-quality risk stays open in the risk register (R-07). |
| D18 | Prompt-hash cache for re-runs with `ClaudeClaimProvider` (D4) | Not built | Replay already reuses the claims stored with the run, so replays are exact (NFR-07). Tests and the default configuration use the deterministic `RuleBasedClaimProvider`. A cache would only make two separate runs of the same resume with Claude agree; that risk stays open (R-02). |
| D10 (kept) | `RunRecord.replay_of` | Unused | Replay writes nothing and returns `evidence_identical` and `score_identical`, so no replay row is needed. |
| D19 | Content-addressed snapshot keys shared by every candidate (`snapshots/{source}/{sha256}`, M2 design) | Keys per candidate: `snapshots/{candidate_id}/{source}/{sha256}` | Fixes INS-10: deleting one candidate (FR-16) can no longer remove a blob another candidate's run depends on. The cost is that two candidates with byte-identical responses store two copies; integrity checking by hash is unchanged. A lock across PostgreSQL and MinIO was the alternative and was rejected as more complex for no benefit at this scale. |

---

## 7. Final documentation (10)

| Document | Contents | Current with the final build |
|---|---|---|
| `README.md` | Architecture, ownership, setup, environment, API, UI, tests, working rules, document index | Yes (updated at M3) |
| `docs/api-contract.md` | Request and response shapes of every endpoint | Yes (v0.4: resume endpoint, one error shape, schema checked by a test) |
| `docs/requirements.md` | FR, NFR and QR identifiers | Yes (QR-07 re-baselined to M3) |
| `docs/milestone2/SE423_M2_report.md` | Architecture, patterns with rationale and rejected alternatives, deviations D1–D16 | Yes, with the M3 changes in this report |
| `docs/milestone3/demo.md` | Rehearsed demo script and Q&A ownership | Yes |
| `docs/ai-usage-log.md` | Every significant AI use, in the six required fields | Yes |
| `migrations/*.sql` | The database schema | Yes (003 adds `runs.collected_at` for QR-05) |

---

## 8. Live demo and individual Q&A (10)

The demo runs the `m3-baseline` build with the script in `docs/milestone3/demo.md`, which was rehearsed end-to-end
(§1.4). Each member presents and answers for their own modules:

| Member | Presents | Main M3 contributions |
|---|---|---|
| Zain Jamshaid | Collection, rate limiting, matching, integration | PR #83 rate limiter, PR #84 NFR-03 and S4, PR #76 S3; in the final PR: QR-05 resume, QR-16 schemas, INS-10 fix, VV-AN-04, white-box extension, records and reports |
| Rabbin Batool | Snapshots, replay, deletion, API, CI | PR #82 repository contract |
| Ilsa Maryam | UI, identity resolution, claim verification, scoring | PR #81 S1, PR #88 S2, failure injection |

Merged to `main` through their own PRs: #81, #82, #83, #85, #86, #87, #88. Merged through the final PR (#95): #76, #79, #84,
#94 (Ilsa Maryam's failure injection) and the fixes listed in §2.3. Several items planned for Rabbin Batool (INS-10,
QR-16) were done by Zain Jamshaid in the final PR; Rabbin Batool reviews them as code owner of the persistence and
API code.

## 9. AI usage disclosure

AI assistance (Claude Code) was used for parts of the code, tests and documentation, including this report. Each
significant use, with the material adopted, the changes made and how it was verified, is recorded in
`docs/ai-usage-log.md`. Before submission each member reviews the rows for their own work and must be able to
explain it.
