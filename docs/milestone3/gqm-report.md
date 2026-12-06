# GQM Measurement Programme — OSINT Evidence Pipeline

SE431 Milestone 3. GQM lead: Zain Jamshaid. Reviewers: Rabbin Batool, Ilsa Maryam.

The M1 plan scheduled GQM for "M4". The course has three milestones, so it is delivered at M3 (same correction as
VV-AN-03 in the V&V plan).

All numbers below are measured, not estimated. Repository and CI data come from `tools/gqm_metrics.py`, which reads
GitHub through the `gh` CLI; its raw output is `docs/records/m3/gqm-metrics.json` (collected 2026-12-06). Test and
coverage data come from the commands quoted in each row.

## 1. Goal

| Facet | Value |
|---|---|
| Analyse | the quality-assurance process of the project (reviews, inspection, testing, CI gates) |
| for the purpose of | evaluating how well it finds defects and stops them from reaching `main` |
| with respect to | defect detection, test adequacy and gate compliance |
| from the viewpoint of | the project team |
| in the context of | a three-person, one-semester course project (SE423/SE431, Fall 2026) |

## 2. Questions and metrics

| Question | Metric | Definition |
|---|---|---|
| **Q1.** Which quality activities find the defects, and how severe are they? | M1.1 Defects by origin | Count of GitHub issues labelled `defect`, grouped by `origin:*` |
| | M1.2 Defects by severity | Same issues, grouped by `severity:*` |
| | M1.3 Defect closure | Closed / total, and the open issues |
| **Q2.** Does the automated test suite adequately cover the core business logic? | M2.1 Line and branch coverage of `pipeline.core` | `pytest --cov=pipeline/core --cov-branch` |
| | M2.2 Tests per level | `pytest --collect-only`, by directory |
| | M2.3 Requirements with a passing automated test | Must-FRs in the RTM with ≥ 1 passing test (QR-02) |
| **Q3.** Are the merge gates (CI, independent review, merge commits, test-first) actually followed? | M3.1 CI success rate on `main` | Completed push runs on `main` that succeeded / all |
| | M3.2 Independent review | Merged PRs with an approval from someone other than the author / merged PRs |
| | M3.3 Merge commits | Merged PRs whose merge commit has two parents / merged PRs |
| | M3.4 Test-first M3 branches | M3 PRs whose first commit changes only `tests/` / M3 PRs |

## 3. Data

### Q1 — defects

| Metric | Value |
|---|---|
| M1.1 by origin | inspection 12, black-box 4, review 2, CI 1 (total 19). White-box testing found 1 defect, which duplicated INS-08 and was merged into it. |
| M1.2 by severity | High 3, Medium 6, Low 10. Critical 0. |
| M1.3 closure | 17 of 19 closed (89 %). Open: #48 INS-10 (Low, deferred to M3, Rabbin Batool) and #57 (CI YAML, High). #57 was fixed by PR #72 on 2026-11-22, but the issue was never closed. |

Static-analysis findings (73 items, SA-01..73) are tracked in the static analysis report, not as issues, so they are
not counted in M1.1.

### Q2 — test adequacy

Measured on `feature/m3-nfr03-performance` (`main` at `e4b5c3d` plus the two NFR-03 commits), Windows 11, Python 3.11.

| Metric | Value |
|---|---|
| M2.1 coverage of `pipeline.core` | 1,670 statements, 21 missed; 384 branches, 11 partial: **98 %** (gate 60 %) |
| M2.2 tests | 740 collected: unit 512 (collection 132, adapters 94, scoring 93, matching 75, identity 71, snapshot 35, core 12), black-box 144, system 36, white-box 34, integration 11, stress 3. 729 non-integration passed; the 11 integration tests need PostgreSQL and MinIO and ran green in CI |
| M2.3 Must-FRs with a passing test | 15 of 15 (QR-02 met; RTM v2) |

### Q3 — gate compliance

| Metric | Value |
|---|---|
| M3.1 CI on `main` pushes | 9 of 55 runs green (16 %) over the whole history. **Before** PR #72 (2026-11-22) 0 of 46: `ci.yml` was invalid YAML, so every run failed at parse time (issue #57). **After** PR #72: 9 of 9 green (100 %). |
| M3.2 independent review | 9 of 47 merged PRs (19 %). PRs #1–#38 (2026-11-19) were authored and merged by the same person, with no review, before branch protection was enabled. Every PR merged since (#69–#78) was approved and merged by a non-author: 9 of 9 (100 %). |
| M3.3 merge commits | 47 of 47 (100 %). Squash and rebase merging are disabled in the repository settings. |
| M3.4 test-first M3 branches | 3 of 3 opened M3 PRs (#81, #82, #83) start with a test-only commit. The NFR-03 branch also starts with a failing test. |

## 4. Interpretation

**Q1.** The Fagan-style inspection was the most productive activity: 12 of 19 defects, including 2 of the 3 High
ones (INS-01 shared rate limiters, INS-02 job-id conflict on replay). Black-box EP/BVA design found 4 input-validation
defects that the unit tests had missed (BB-DEF-01..04), which shows that designing tests from the specification adds
value even at 98 % coverage. Because every defect was logged on 2026-11-19, after it had already been fixed, the
mean time-to-close is 0 days and says nothing. *Corrective action:* from M3 a defect is logged when it is found, and
its pull request closes it by reference.

**Q2.** Line and branch coverage are far above the 60 % gate, so coverage is no longer a useful signal of where tests
are missing. The NFR-03 defect shows this. `vector_index.py` had 100 % coverage, yet search took a median of 1.8 s against a
300 ms requirement, because no test measured it. *Lesson:* every non-functional requirement needs its own test.
NFR-03 now has one (`tests/stress/test_nfr03_performance.py`).

**Q3.** For most of M2 the gates existed only on paper. CI could not parse its workflow, and 38 pull requests were
merged without review. Once the CI YAML was fixed and branch protection was enabled by 2026-11-22 (one non-author
approval, the `test` check required, code owners, admins included), compliance went to 100 % on every measured
gate. The test-first rule adopted for M3 is also followed so far. M3.1 and M3.2 are therefore reported in two
parts. The whole-history figure is the honest one for the project. The post-protection figure shows that the
corrective action worked.

## 5. Actions

| # | Action | Owner | Status |
|---|---|---|---|
| A1 | Log defects when found; close them from the fixing PR (`Closes #n`) | all | Adopted for M3 |
| A2 | Close #57 with a reference to PR #72 | Rabbin Batool (assignee) | Open |
| A3 | Every NFR gets a dedicated automated test (NFR-03 done) | requirement owners | In progress |
| A4 | Re-run `tools/gqm_metrics.py` on the `m3-baseline` commit and update section 3 | Zain Jamshaid | Before submission |
