# White-Box Test Design — Milestone 3 extension (SE431)

The V&V plan (§9, W13 − 8 days) scheduled a white-box extension to four more functions, and the M2 static-analysis
recommendation R-3 asked for the input validators to be covered path by path. The QR-05 fix added a fifth function
(`PipelineRun.resume`) whose wrong branch could finish a run twice or resume one that never collected anything, so it
is included too. The V&V plan assigned the extension to Ilsa Maryam; it was written at M3 by Zain Jamshaid when the
remaining M3 items were completed in one integration branch.

Method, CFG conventions, the three ways of computing V(G) and the test-id scheme are the same as in
[`docs/milestone2/whitebox-test-design.md`](../milestone2/whitebox-test-design.md) §0. New test-id prefixes: `INP`
(input validation, M1/M3 boundary) and `REC` (recovery, M6). Tests: `tests/whitebox/test_basis_paths_m3.py`. Raw run
and coverage output: [`docs/records/m3/whitebox-coverage.txt`](../records/m3/whitebox-coverage.txt).

| # | Function | File | Why it matters | Requirements |
|---|---|---|---|---|
| 6 | `CandidateInput.__post_init__` | `pipeline/core/inputs.py:28` | Every candidate enters here; a missed branch lets a bad handle reach a collector URL | FR-01, NFR-03 |
| 7 | `JobRequirementInput.__post_init__` | `pipeline/core/inputs.py:53` | A blank skill would match nothing and silently lower coverage | FR-10 |
| 8 | `_check_number` | `pipeline/core/inputs.py:91` | Guards every float in `RunConfig`; NaN once disabled the threshold check (BB-DEF-02) | FR-05, FR-09 |
| 9 | `RatingClaimRule.verify` | `pipeline/core/scoring/rules.py:138` | Labels rating claims supported / partial / unsupported | FR-12, QR-01 |
| 10 | `PipelineRun.resume` | `pipeline/core/pipeline.py:195` | Finishes an interrupted run from its snapshots only | QR-05, FR-14 |

**Ruff McCabe values** (ruff 0.17.5, matching lines only):

```
$ ruff check pipeline/core/inputs.py pipeline/core/scoring/rules.py pipeline/core/pipeline.py --select C901 --config "lint.mccabe.max-complexity=0" --output-format concise
pipeline\core\inputs.py:28:9: C901 `__post_init__` is too complex (7 > 0)
pipeline\core\inputs.py:53:9: C901 `__post_init__` is too complex (4 > 0)
pipeline\core\inputs.py:91:5: C901 `_check_number` is too complex (3 > 0)
pipeline\core\pipeline.py:195:15: C901 `resume` is too complex (5 > 0)
pipeline\core\scoring\rules.py:138:9: C901 `verify` is too complex (4 > 0)
```

The V&V plan listed `RatingClaimRule.verify` as V(G) = 6. That figure predates the M2 refactoring that moved the
threshold decision into `_threshold_label` (rules.py:127); the function as it stands has V(G) = 4, and
`_threshold_label`'s two outcomes are covered by WB-SCO-19.

**Linear independence.** Same check as M2 (edge-count vectors, rank with exact fractions; a scratch script, not a
repository file). Every basis set has full rank and covers every edge:

```
candidate_post_init E=17 N=12 V(G)=7 paths=7 rank=7 all_edges_covered=True
job_post_init E=9 N=7 V(G)=4 paths=4 rank=4 all_edges_covered=True
check_number E=6 N=5 V(G)=3 paths=3 rank=3 all_edges_covered=True
rating_verify E=10 N=8 V(G)=4 paths=4 rank=4 all_edges_covered=True
resume E=14 N=11 V(G)=5 paths=5 rank=5 all_edges_covered=True
```

---

## 6. `CandidateInput.__post_init__` — `pipeline/core/inputs.py`

### 6.1 Code with node numbers

```python
28  def __post_init__(self):
29      if not self.name or not self.name.strip() or len(self.name) > 200:            # N1  predicate (3 conditions)
30          raise ValidationError("name must be 1-200 characters", ...)                # N2  exit
31      if not EMAIL_RE.match(self.email or ""):                                     # N3  predicate
32          raise ValidationError("email is not a valid address", ...)                 # N4  exit
33      if not self.resume_text or len(self.resume_text) > MAX_RESUME_CHARS:         # N5  predicate (2 conditions)
34          raise ValidationError(f"resume_text must be 1-{MAX_RESUME_CHARS} ...", ...) # N6  exit
37      for source, handle in self.handles.items():                                  # N7  loop predicate
38          if source not in SOURCES:                                                # N8  predicate
39              raise ValidationError(f"unknown source '{source}'", ...)            # N9  exit
40          if not HANDLE_RULES[source].match(handle or ""):                         # N10 predicate
41              raise ValidationError(f"invalid {source} handle", ...)              # N11 exit
```

### 6.2 Control flow graph

```mermaid
flowchart TD
    N1{"N1: name empty, blank or > 200?"} -->|yes| N2["N2: raise name"]
    N1 -->|no| N3{"N3: email does not match?"}
    N3 -->|yes| N4["N4: raise email"]
    N3 -->|no| N5{"N5: resume empty or > 50 000?"}
    N5 -->|yes| N6["N6: raise resume_text"]
    N5 -->|no| N7{"N7: next handle?"}
    N7 -->|yes| N8{"N8: source unknown?"}
    N7 -->|done| X((X))
    N8 -->|yes| N9["N9: raise handles"]
    N8 -->|no| N10{"N10: handle does not match the source rule?"}
    N10 -->|yes| N11["N11: raise handles.source"]
    N10 -->|no| N7
    N2 --> X
    N4 --> X
    N6 --> X
    N9 --> X
    N11 --> X
```

### 6.3 Cyclomatic complexity

| Method | Working | V(G) |
|---|---|---|
| E − N + 2 | E = 17 (1→2, 1→3, 2→X, 3→4, 3→5, 4→X, 5→6, 5→7, 6→X, 7→8, 7→X, 8→9, 8→10, 9→X, 10→11, 10→7, 11→X); N = 12 (N1–N11, X) | 17 − 12 + 2 = **7** |
| P + 1 | Predicates N1, N3, N5, N7 (loop), N8, N10 → P = 6 | 6 + 1 = **7** |
| Regions | R1 {1,2,X,4,3}; R2 {3,4,X,6,5}; R3 {5,6,X,7}; R4 {7,X,9,8}; R5 {8,9,X,11,10}; R6 loop {7,8,10}; R7 outer | **7** |
| Ruff C901 | `__post_init__ is too complex (7 > 0)` (line 28) | **7** ✔ |

N1 has three conditions and N5 two; Ruff counts decisions only. The extra conditions get condition-coverage tests
(WB-INP-08..10). N10's `handle or ""` is a hidden decision for a `None` handle (WB-INP-11).

### 6.4 Basis paths and test cases

| ID | Path | Input (other fields valid) | Expected output | Req |
|---|---|---|---|---|
| WB-INP-01 | P1 1-2-X | `name=""` | `ValidationError`, field `name` | FR-01 |
| WB-INP-02 | P2 1-3-4-X | `email="octo.example.org"` | field `email` | FR-01 |
| WB-INP-03 | P3 1-3-5-6-X | `resume_text=""` | field `resume_text` | FR-01 |
| WB-INP-04 | P4 1-3-5-7-X | `handles={}` (loop body never entered) | valid, `handles == {}` | FR-01 ("zero or more handles") |
| WB-INP-05 | P5 1-3-5-7-8-9-X | `handles={"gitlab": "octo"}` | field `handles` | FR-01 |
| WB-INP-06 | P6 1-3-5-7-8-10-11-X | `handles={"github": "-octo"}` | field `handles.github` | FR-01, NFR-03 |
| WB-INP-07 | P7 1-3-5-7-8-10-7-X | `handles={"github": "octo-dev"}` (loop once) | valid | FR-01 |
| WB-INP-08 | N1 condition 2 | `name="   "` | field `name` | FR-01 |
| WB-INP-09 | N1 condition 3 | `name` of 201 characters | field `name` | FR-01 |
| WB-INP-10 | N5 condition 2 | `resume_text` of 50 001 characters | field `resume_text` | FR-01 |
| WB-INP-11 | N10 `handle or ""` | `handles={"github": None}` | field `handles.github` (no `TypeError`) | FR-01 |

---

## 7. `JobRequirementInput.__post_init__` — `pipeline/core/inputs.py`

### 7.1 Code with node numbers

```python
53  def __post_init__(self):
54      if not (self.id or "").strip() or not (self.title or "").strip():            # N1  predicate (2 conditions)
55          raise ValidationError("job id and title are required", ...)              # N2  exit
56      if not self.required_skills or len(self.required_skills) > 50:               # N3  predicate (2 conditions)
57          raise ValidationError("required_skills must contain 1-50 skills", ...)   # N4  exit
58      if any(not s or not s.strip() for s in self.required_skills):                # N5  predicate (generator)
59          raise ValidationError("required_skills cannot contain blanks", ...)      # N6  exit
```

### 7.2 Control flow graph

```mermaid
flowchart TD
    N1{"N1: id or title blank?"} -->|yes| N2["N2: raise id"]
    N1 -->|no| N3{"N3: no skills or > 50?"}
    N3 -->|yes| N4["N4: raise required_skills"]
    N3 -->|no| N5{"N5: any blank skill?"}
    N5 -->|yes| N6["N6: raise blanks"]
    N5 -->|no| X((X))
    N2 --> X
    N4 --> X
    N6 --> X
```

### 7.3 Cyclomatic complexity

| Method | Working | V(G) |
|---|---|---|
| E − N + 2 | E = 9 (1→2, 1→3, 2→X, 3→4, 3→5, 4→X, 5→6, 5→X, 6→X); N = 7 | 9 − 7 + 2 = **4** |
| P + 1 | N1, N3, N5 → P = 3 | **4** |
| Regions | R1 {1,2,X,4,3}; R2 {3,4,X,6,5}; R3 {5,6,X}; R4 outer | **4** |
| Ruff C901 | `__post_init__ is too complex (4 > 0)` (line 53) | **4** ✔ |

### 7.4 Basis paths and test cases

| ID | Path | Input | Expected output | Req |
|---|---|---|---|---|
| WB-INP-12 | P1 1-2-X | `id="  "` | `ValidationError` | FR-10 |
| WB-INP-13 | P2 1-3-4-X | `required_skills=()` | field `required_skills` | FR-10 |
| WB-INP-14 | P3 1-3-5-6-X | `("Python", " ")` | message mentions blanks | FR-10 |
| WB-INP-15 | P4 1-3-5-X | `("Python",)` | valid | FR-10 |
| WB-INP-16 | N1 condition 2 | valid id, `title=""` | `ValidationError` | FR-10 |
| WB-INP-17 | N3 condition 2 | 51 skills | field `required_skills` | FR-10 |
| WB-INP-18 | N5 generator `not s` | `("",)` | `ValidationError` | FR-10 |

---

## 8. `_check_number` — `pipeline/core/inputs.py`

### 8.1 Code with node numbers

```python
91  def _check_number(name: str, value, low: float, high: float = math.inf) -> None:
93      if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):  # N1 (3)
94          raise ValidationError(f"{name} must be a finite number", ...)                            # N2 exit
95      if not low <= value <= high:                                                                 # N3 (2)
96          raise ValidationError(f"{name} must be in [{low}, {high}]", ...)                          # N4 exit
```

### 8.2 Control flow graph

```mermaid
flowchart TD
    N1{"N1: bool, not a number, or not finite?"} -->|yes| N2["N2: raise finite"]
    N1 -->|no| N3{"N3: outside low..high?"}
    N3 -->|yes| N4["N4: raise range"]
    N3 -->|no| X((X))
    N2 --> X
    N4 --> X
```

### 8.3 Cyclomatic complexity

| Method | Working | V(G) |
|---|---|---|
| E − N + 2 | E = 6 (1→2, 1→3, 2→X, 3→4, 3→X, 4→X); N = 5 | 6 − 5 + 2 = **3** |
| P + 1 | N1, N3 → P = 2 | **3** |
| Regions | R1 {1,2,X,4,3}; R2 {3,4,X}; R3 outer | **3** |
| Ruff C901 | `_check_number is too complex (3 > 0)` | **3** ✔ |

### 8.4 Basis paths and test cases

| ID | Path | Input `(value, low, high)` | Expected output | Req |
|---|---|---|---|---|
| WB-INP-19 | P1 1-2-X | `(nan, 0, 1)` | "must be a finite number" | FR-09 (BB-DEF-02) |
| WB-INP-20 | P2 1-3-4-X | `(-0.5, 0, 1)` | "must be in [0.0, 1.0]" | FR-09 |
| WB-INP-21 | P3 1-3-X | `(0.5, 0, 1)` | returns `None` | FR-09 |
| WB-INP-22 | N1 condition 1 | `True` | "finite" (a bool is not accepted as 1) | FR-05, FR-09 |
| WB-INP-23 | N1 condition 2 | `"0.5"` | "finite" | FR-05, FR-09 |
| WB-INP-24 | N1 condition 3 | `inf` | "finite" | FR-05, FR-09 |
| WB-INP-25 | N3 upper half | `(1.5, 0, 1)` | `ValidationError` | FR-09 |

Related decision: `RunConfig` now also rejects `link_threshold = 0` (inputs.py:75, VV-AN-04), tested by
`test_wb_inp_run_config_rejects_a_zero_link_threshold` and black-box BB-FR01-22. This closes WB-OBS-02 of the M2
design: `IdentityResolver._link` itself still treats confidence ≥ threshold as linked (WB-IDN-06 still holds), but
no run can be configured with a threshold of 0 any more.

---

## 9. `RatingClaimRule.verify` — `pipeline/core/scoring/rules.py`

### 9.1 Code with node numbers

```python
138  def verify(self, claim, evidence, run_id) -> Verdict:
139      platform = claim.subject.lower()                                                 # N1
140      used, ratings, ranks = [], [], []                                                # N1
141      for n in evidence:                                                               # N2  loop predicate
142          if n.kind == "achievement" and n.value.get("platform") == platform:          # N3  predicate (2 conditions)
143              found = [r for r in (rating, max_rating) if r is not None]               # N4
144              used += [n] if found else []                                             # N4  conditional expression
145              ratings += found                                                         # N4
146              ranks += [n.value["rank"]] if found and n.value.get("rank") else []      # N4  conditional expression
147      if not ratings or not claim.rating:                                              # N5  predicate (2 conditions)
148          return _verdict(claim, run_id, UNSUPPORTED, [], "no ... rating evidence found")  # N6 exit
149      best = max(ratings)                                                              # N7
150      rank = f" (rank ...)" if ranks else ""                                           # N7  conditional expression
151      rationale = f"best observed {platform} rating {best}{rank} ..."                  # N7
152      return _verdict(claim, run_id, _threshold_label(best, claim.rating), used, rationale)  # N7 exit
```

### 9.2 Control flow graph

```mermaid
flowchart TD
    N1["N1: platform, used, ratings, ranks"] --> N2{"N2: next evidence node?"}
    N2 -->|yes| N3{"N3: achievement on this platform?"}
    N2 -->|done| N5{"N5: no ratings or no claimed rating?"}
    N3 -->|yes| N4["N4: collect rating / max_rating / rank"]
    N3 -->|no| N2
    N4 --> N2
    N5 -->|yes| N6["N6: return unsupported"]
    N5 -->|no| N7["N7: best, rationale, return _threshold_label"]
    N6 --> X((X))
    N7 --> X
```

### 9.3 Cyclomatic complexity

| Method | Working | V(G) |
|---|---|---|
| E − N + 2 | E = 10 (1→2, 2→3, 2→5, 3→4, 3→2, 4→2, 5→6, 5→7, 6→X, 7→X); N = 8 | 10 − 8 + 2 = **4** |
| P + 1 | N2 (loop), N3, N5 → P = 3 | **4** |
| Regions | R1 {2,3} (skip edge); R2 {2,3,4}; R3 {5,6,X,7}; R4 outer | **4** |
| Ruff C901 | `verify is too complex (4 > 0)` (line 138) | **4** ✔ |

### 9.4 Basis paths and test cases

Evidence nodes are built directly (`EvidenceNode(..., kind, {"platform", "rating", "max_rating", "rank"}, "$")`).

| ID | Path | Claim / evidence | Expected output | Req |
|---|---|---|---|---|
| WB-SCO-12 | P1 1-2-5-6-X | Codeforces 1600 / none | `unsupported`, no evidence ids | FR-12 |
| WB-SCO-13 | P2 1-2-3-2-5-6-X | 1600 / a `skill` node | `unsupported` | FR-12 |
| WB-SCO-14 | P3 1-2-3-4-2-5-7-X | 1600 / achievement rating 1650 | `supported`, evidence `("n1",)` | FR-12 |
| WB-SCO-15 | P4 1-2-3-4-2-5-6-X | 1600 / achievement with no rating | `unsupported`, no evidence ids | FR-12 |
| WB-SCO-16 | N3 condition 2 | Codeforces claim / LeetCode achievement | `unsupported` | FR-12 |
| WB-SCO-17 | N5 condition 2 | claim with `rating=None` / rating 1700 | `unsupported` | FR-12 |
| WB-SCO-18 | N4, N7 conditional expressions | 1600 / rating 1400, max 1610, rank expert | `supported`; rationale names 1610 and "rank expert" | FR-12 |
| WB-SCO-19a/b | callee `_threshold_label` | 1600 / best 1280; best 1279 | `partially_supported` at exactly 80 %; `unsupported` below | FR-12 |

P4 is the only path through N4 that still ends unsupported: the node is on the right platform but carries no rating,
so it is not added to `used` and the verdict cites no evidence.

---

## 10. `PipelineRun.resume` — `pipeline/core/pipeline.py`

### 10.1 Code with node numbers

```python
195  async def resume(self, run_id, observer=None) -> ScoreReport:
201      run = self._repos.runs.get(run_id)                                               # N1
202      if run is None:                                                                  # N2  predicate
203          raise ValidationError("run not found", code="RUN_NOT_FOUND", ...)            # N3  exit
204      if run_id in self._active:                                                       # N4  predicate
205          raise ValidationError("run is still in progress", code="RUN_IN_PROGRESS")    # N5  exit
206      if run.status not in ("running", "failed") or run.collected_at is None:          # N6  predicate (2 conditions)
207          raise ValidationError(..., code="RUN_NOT_RESUMABLE", ...)                    # N7  exit
212      record = ...; job = ...; self._active.add(run_id)                                # N8
215      try:                                                                             # N8  predicate (raises?)
216          report, _ = await self._analyse(..., persist=True, reuse_claims=True)        # N8
217      except Exception as exc:
218          self._record_failure(run, exc); raise                                        # N9  (finally runs) exit
220      finally:
221          self._active.discard(run_id)                                                 # N9 / N10
222      return self._finish(run, report, "run_resumed")                                  # N10 exit
```

### 10.2 Control flow graph

```mermaid
flowchart TD
    N1["N1: run = runs.get(run_id)"] --> N2{"N2: run is None?"}
    N2 -->|yes| N3["N3: raise RUN_NOT_FOUND"]
    N2 -->|no| N4{"N4: run active in this process?"}
    N4 -->|yes| N5["N5: raise RUN_IN_PROGRESS"]
    N4 -->|no| N6{"N6: status not running/failed, or not collected?"}
    N6 -->|yes| N7["N7: raise RUN_NOT_RESUMABLE"]
    N6 -->|no| N8{"N8: mark active; _analyse raises?"}
    N8 -->|yes| N9["N9: record failure; discard; re-raise"]
    N8 -->|no| N10["N10: discard; finish as done/partial"]
    N3 --> X((X))
    N5 --> X
    N7 --> X
    N9 --> X
    N10 --> X
```

### 10.3 Cyclomatic complexity

| Method | Working | V(G) |
|---|---|---|
| E − N + 2 | E = 14 (1→2, 2→3, 2→4, 3→X, 4→5, 4→6, 5→X, 6→7, 6→8, 7→X, 8→9, 8→10, 9→X, 10→X); N = 11 | 14 − 11 + 2 = **5** |
| P + 1 | N2, N4, N6, N8 (try/except) → P = 4 | **5** |
| Regions | R1 {2,3,X,5,4}; R2 {4,5,X,7,6}; R3 {6,7,X,9,8}; R4 {8,9,X,10}; R5 outer | **5** |
| Ruff C901 | `resume is too complex (5 > 0)` (line 195) | **5** ✔ |

`except Exception` does not catch `asyncio.CancelledError` (a `BaseException`). When the process is stopped during a
resume, control goes from N8 through `finally` straight to X, skipping N9: the run is not marked failed and the
in-process guard is released. McCabe does not count this edge; WB-REC-07 covers it.

### 10.4 Basis paths and test cases

| ID | Path | Setup | Expected output | Req |
|---|---|---|---|---|
| WB-REC-01 | P1 1-2-3-X | no run stored | `RUN_NOT_FOUND` | QR-05 |
| WB-REC-02 | P2 1-2-4-5-X | run collected; id in `_active` | `RUN_IN_PROGRESS` | QR-05 |
| WB-REC-03 | P3 1-2-4-6-7-X | status `done`, collected | `RUN_NOT_RESUMABLE` | QR-05 |
| WB-REC-04 | P4 1-2-4-6-8-9-X | run failed after collection; claim provider still broken | `ScoringError`; run `failed`, `collected_at` kept | QR-05, INS-04 |
| WB-REC-05 | P5 1-2-4-6-8-10-X | run failed after collection; working provider | run `done`; stored report equals the returned one | QR-05 |
| WB-REC-06 | N6 condition 2 | status `running`, `collected_at` None | `RUN_NOT_RESUMABLE` | QR-05 |
| WB-REC-07 | N8 → finally → X | resume stopped by `CancelledError` | run stays `failed`, `_active` empty; a later resume finishes it | QR-05 |

A sixth test, `test_wb_rec_cancellation_is_not_recorded_as_a_failure`, checks the same `except Exception` decision
on `execute`: a stopped run stays `running`, which is what makes it resumable. The end-to-end QR-05 tests (kill
during extraction, resume with an HTTP client that has no routes, zero fetches, same evidence and score, replay
identical) are in `tests/system/test_recovery.py` and, on Postgres and MinIO, in
`tests/integration/test_pipeline_postgres.py`.

---

## 11. Results

**Execution.** `pytest tests/whitebox -v --cov=pipeline/core --cov-branch`: 77 passed (34 from M2, 43 added at M3),
0 failed. Full output: [`docs/records/m3/whitebox-coverage.txt`](../records/m3/whitebox-coverage.txt).

**Per-function coverage achieved by `tests/whitebox/test_basis_paths_m3.py` alone** (coverage.py JSON report,
function summaries):

| Function | Statements | Missed | Branches | Partial | Branch coverage |
|---|---|---|---|---|---|
| `CandidateInput.__post_init__` | 11 | 0 | 12 | 0 | 100 % |
| `JobRequirementInput.__post_init__` | 6 | 0 | 6 | 0 | 100 % |
| `_check_number` | 4 | 0 | 4 | 0 | 100 % |
| `RatingClaimRule.verify` | 14 | 0 | 6 | 0 | 100 % |
| `_threshold_label` | 3 | 0 | 2 | 0 | 100 % |
| `PipelineRun.resume` | 17 | 0 | 6 | 0 | 100 % |

The V&V plan's exit criterion for this activity ("basis paths tested, 100 % branch") is met for all five functions.

**Anomalies.** No new anomaly was found. The path analysis of `RatingClaimRule.verify` confirmed that a platform
node without a rating is never cited as evidence (P4), and the analysis of `resume` confirmed that a stopped resume
cannot leave a run locked in the in-process guard (WB-REC-07). WB-OBS-02 from M2 is closed by VV-AN-04 (§8).
