# GQM Measurement Programme — OSINT Evidence Pipeline

SE431 Milestone 3. GQM lead: Zain Jamshaid. Reviewers: Rabbin Batool, Ilsa Maryam.

The M1 plan scheduled GQM for "M4". The course has three milestones, so it is delivered at M3 (same correction as
VV-AN-03 in the V&V plan).

All numbers below are measured, not estimated. Repository and CI data come from `tools/gqm_metrics.py`, which reads
GitHub through the `gh` CLI; its raw output is `docs/records/m3/gqm-metrics.json`. It was first collected on
2026-12-06 and collected again on 2026-12-07 on the final build, before the final pull request was merged (action A4);
the tables below are the 2026-12-07 values, with the 2026-12-06 value where it helps to show the change. Test and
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

| Metric | Value (2026-12-07) |
|---|---|
| M1.1 by origin | inspection 12, automated tests 5 (new at M3), black-box 4, review 2, CI 1 (total 24). White-box testing found 1 defect at M2, which duplicated INS-08 and was merged into it. |
| M1.2 by severity | High 6, Medium 7, Low 11. Critical 0. |
| M1.3 closure | 19 of 24 closed (79 %). Open: #48 INS-10 and #89–#92 (M3-DEF-01..04). All five are fixed in the final pull request and close when it is merged, which gives 24 of 24. On 2026-12-06 the figure was 17 of 19, with #57 open although fixed; it was closed on 2026-12-07. |

Static-analysis findings (73 items, SA-01..73) are tracked in the static analysis report, not as issues, so they are
not counted in M1.1.

### Q2 — test adequacy

Measured on the final build (`chore/m3-final-integration` at `ee6582a`), Windows 11, Python 3.11, and in CI.

| Metric | Value (2026-12-07) |
|---|---|
| M2.1 coverage of `pipeline.core` | 1,709 statements, 16 missed; 396 branches, 11 partial: **99 %** (gate 60 %). On 2026-12-06: 98 %. |
| M2.2 tests | 839 collected: unit 538 (collection 135, adapters 109, scoring 93, matching 75, identity 71, snapshot 37, core 18), black-box 144, white-box 77, system 49, integration 28, stress 3. 811 non-integration passed locally; all 839 passed in CI run 47859890595. On 2026-12-06: 740. |
| M2.3 Must-FRs with a passing test | 15 of 15 (QR-02 met; RTM v3) |

### Q3 — gate compliance

| Metric | Value (2026-12-07) |
|---|---|
| M3.1 CI on `main` pushes | 16 of 62 runs green (26 %) over the whole history. **Before** PR #72 (2026-11-22) 0 of 46: `ci.yml` was invalid YAML, so every run failed at parse time (issue #57). **After** PR #72: 16 of 16 green (100 %). |
| M3.2 independent review | 16 of 54 merged PRs (30 %). PRs #1–#38 (2026-11-19) were authored and merged by the same person, with no review, before branch protection was enabled. Every PR merged since (#69–#88, 16 PRs) had an approval from someone other than the author: 16 of 16 (100 %). Merged by someone other than the author: 11 of 16; the other 5 (#83, #85, #86, #87 by Zain Jamshaid, #88 by Ilsa Maryam) were merged by their author after a teammate's approval, which branch protection allows. |
| M3.3 merge commits | 54 of 54 (100 %). Squash and rebase merging are disabled in the repository settings. |
| M3.4 test-first M3 branches | 5 of 5 M3 feature branches (#81, #82, #83, #84, #88) start with a test-only commit. The M3 fixes in the final pull request follow the same order: each starts with a commit that adds only failing tests (`docs/records/m3/red-runs.txt`). |

## 4. Interpretation

**Q1.** The Fagan-style inspection was the most productive activity: 12 of 19 defects, including 2 of the 3 High
ones (INS-01 shared rate limiters, INS-02 job-id conflict on replay). Black-box EP/BVA design found 4 input-validation
defects that the unit tests had missed (BB-DEF-01..04), which shows that designing tests from the specification adds
value even at 98 % coverage. Because every M2 defect was logged on 2026-11-19, after it had already been fixed, the
M2 time-to-close says nothing. *Corrective action:* from M3 a defect is logged when it is found, and its pull request
closes it by reference. At M3 the automated tests written for specific requirements were the most productive
activity: 5 defects, 3 of them High, each found by the first test written for its requirement (NFR-03, QR-05,
QR-16), in code that already had high line coverage. The M3 defects were still logged in one batch when the final
pull request was prepared, a day or two after they were found, so A1 is only partly followed.

**Q2.** Line and branch coverage are far above the 60 % gate, so coverage is no longer a useful signal of where tests
are missing. The NFR-03 defect shows this. `vector_index.py` had 100 % coverage, yet search took a median of 1.8 s against a
300 ms requirement, because no test measured it. *Lesson:* every non-functional requirement needs its own test.
NFR-03 now has one (`tests/stress/test_nfr03_performance.py`).

**Q3.** For most of M2 the gates existed only on paper. CI could not parse its workflow, and 38 pull requests were
merged without review. Once the CI YAML was fixed and branch protection was enabled by 2026-11-22 (one non-author
approval, the `test` check required, code owners, admins included), compliance went to 100 % on every measured
gate. The test-first rule adopted for M3 was followed on every M3 branch. One weakness remains: 5 of the 16 PRs
since protection were merged by their own author after approval; the approval is independent, the merge is not. M3.1 and M3.2 are therefore reported in two
parts. The whole-history figure is the honest one for the project. The post-protection figure shows that the
corrective action worked.

## 5. Actions

| # | Action | Owner | Status (2026-12-07) |
|---|---|---|---|
| A1 | Log defects when found; close them from the fixing PR (`Closes #n`) | all | Adopted; partly followed (M3 defects logged in one batch, closed from the final PR) |
| A2 | Close #57 with a reference to PR #72 | Rabbin Batool (assignee) | Done 2026-12-07 |
| A3 | Every NFR gets a dedicated automated test | requirement owners | Done for NFR-03, QR-05 (NFR-07) and QR-16; QR-01 has no test because the corpus was not collected |
| A4 | Re-run `tools/gqm_metrics.py` on the final build and update section 3 | Zain Jamshaid | Done 2026-12-07, before the merge of the final PR |
| A5 | Let a member other than the author merge each pull request | all | New |
