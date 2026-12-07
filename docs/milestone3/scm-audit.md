# SCM Audit — Milestone 3

SE431 Milestone 3. SCM audit lead: Zain Jamshaid. Reviewers: Rabbin Batool, Ilsa Maryam.

This audit runs the checklist in `docs/milestone2/scm.md` §7 against the real repository
(https://github.com/ZainJ5/osint-evidence-pipeline). It was run on 2026-12-06 against `origin/main` at `e4b5c3d` and
the open M3 pull requests. Every result below can be reproduced with the command shown. GitHub data was read with
the `gh` CLI. Aggregate numbers are in `docs/records/m3/gqm-metrics.json`.

It must be run again on the `m3-baseline` commit once the M3 pull requests are merged (§4).

## 1. Repository controls in force

`gh api repos/ZainJ5/osint-evidence-pipeline/branches/main/protection` and `gh api repos/ZainJ5/osint-evidence-pipeline`:

| Control | Setting | Meets SQAP §10 |
|---|---|---|
| Required approving reviews | 1, stale approvals dismissed on new commits | Yes |
| Code owner review | Required (`.github/CODEOWNERS`, per module) | Yes |
| Required status check | `test` (the whole CI job), branch must be up to date | Yes |
| Applies to administrators | Yes | Yes |
| Force pushes / branch deletion on `main` | Not allowed | Yes |
| Merge methods | Merge commit only; squash and rebase disabled | Yes |
| Secret scanning | `gitleaks` step over the full history in every CI run | Yes |

## 2. Checklist results

| # | Check (scm.md §7) | Command | Result |
|---|---|---|---|
| C1 | Every commit added to `main` came through a merged PR with one non-author approval | `git log --first-parent --no-merges m2-baseline..origin/main`; approvals from `gh pr list --state merged --json reviews` | **Not met for M2, met since protection.** 4 commits were pushed straight to `main` on 2026-11-19/20 (`f08eb64`, `79216e9`, `d2a94b7`, `924205c`, report wording edits). PRs #1–#38 were merged by their author without review. Since protection was enabled, 9 of 9 merged PRs (#69–#78) had a non-author approval and a non-author merger. No M3 commit has reached `main` yet. |
| C2 | No squash merges | merge-commit parents through the GitHub API (`tools/gqm_metrics.py`) | **Met.** 47 of 47 merged PRs have a two-parent merge commit. |
| C3 | Each M3 branch shows a test commit before the implementation commit | first commit of each M3 PR (`gh pr view N --json commits`) | **Met.** #81 "Add failing test for S1: repository lookup by type"; #82 "Add shared repository contract test (LSP)…" (test only, no code change needed); #83 "Add failing test for rate limiter reuse across event loops"; NFR-03 branch "Add failing NFR-03 tests for collection time and vector search". |
| C4 | `gitleaks` reports no findings over the full history | CI step "Secret scan" | **Met.** Passed on the latest `main` run and on every PR run since PR #72. |
| C5 | CI green on the tagged baseline; coverage artifact present | `gh run list --commit $(git rev-list -n1 m2-baseline)` | **Not met for `m2-baseline`.** The tag points at `740c19e` (PR #38), whose two CI runs failed because `ci.yml` was invalid YAML (#57). The first green `main` build was PR #72's merge, `a33105a` (2026-11-22). Coverage artifacts are present on every green run since. |
| C6 | Migrations in the tag apply cleanly to an empty database | CI step "Migrate database" (fresh `postgres:16` service) | **Met** on every green run. It could not run at `m2-baseline` (see C5). |

## 3. Findings and corrective actions

| ID | Sev. | Finding | Corrective action | Owner | Status |
|---|---|---|---|---|---|
| SCM-01 | Medium | 4 direct pushes to `main` and 38 self-merged, unreviewed PRs during M2 (C1). Contribution history for M2 is weaker than SQAP §10 requires. | Branch protection with admins included (done by 2026-11-22). The audit is re-run at `m3-baseline`. The M2 history is reported as it is, not rewritten. | Zain Jamshaid | Corrective action verified (9/9 since) |
| SCM-02 | Medium | `m2-baseline` tags a commit with red CI (C5) | Tag `m3-baseline` only on a `main` commit whose CI run is green; record the run URL in the SE423 M3 report | Zain Jamshaid (M3 integrator) | Open, done at M3 tag time |
| SCM-03 | Low | Issue records out of date: #57 fixed by PR #72 but open; #58 (CODEOWNERS, templates) done in PR #74 but open; #59–#62 describe M2 documents later corrected by PRs #70, #71, #75 | Close each issue with a comment linking the PR that resolved it | Assignees: Rabbin Batool (#57, #59), Zain Jamshaid (#58, #60, #61), Ilsa Maryam (#62) | Open |
| SCM-04 | Low | M2 PRs #76 (remove fake LLM provider) and #79 (AI usage log) open since 2026-11-22 | Review and merge, or close with a reason, before `m3-baseline` | Zain Jamshaid (author), reviewers | Open |
| SCM-05 | Low | `delete_branch_on_merge` is off, so 19 merged `feature/m2-*` branches remain (37 remote branches in total) | Enable the setting; keep tags as the baselines | Zain Jamshaid | Open |

## 4. Re-run at `m3-baseline`

After the M3 PRs are merged, and before the M3 submission:

```
git fetch origin --tags
git log --first-parent --no-merges m2-baseline..origin/main   # C1: expect no commits after 2026-11-20
python tools/gqm_metrics.py > docs/records/m3/gqm-metrics.json # C2, C3, review and CI rates
gh run list --commit $(git rev-parse origin/main) --json conclusion   # C5: must be success before tagging
git tag -a m3-baseline -m "Milestone 3 baseline" origin/main && git push origin m3-baseline
```
