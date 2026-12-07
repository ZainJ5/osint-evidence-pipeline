# SCM Audit — Milestone 3

SE431 Milestone 3. SCM audit lead: Zain Jamshaid. Reviewers: Rabbin Batool, Ilsa Maryam.

This audit runs the checklist in `docs/milestone2/scm.md` §7 against the real repository
(https://github.com/ZainJ5/osint-evidence-pipeline). It was run on 2026-12-06 against `origin/main` at `e4b5c3d` and
the open M3 pull requests. Every result below can be reproduced with the command shown. GitHub data was read with
the `gh` CLI. Aggregate numbers are in `docs/records/m3/gqm-metrics.json`.

It was run again on 2026-12-07 on the final build, before the final pull request was merged (§5).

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
| Secret scanning | `gitleaks` step in every CI run. Corrected at the re-run (SCM-06): on push and pull-request events it scans only the new commits; a manual run and a weekly scheduled run scan the full history | Yes, since SCM-06 |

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
| SCM-02 | Medium | `m2-baseline` tags a commit with red CI (C5) | Tag `m3-baseline` only on a `main` commit whose CI run is green; record the run URL in the SE423 M3 report | Zain Jamshaid (M3 integrator) | Closed (§5, C5) |
| SCM-03 | Low | Issue records out of date: #57 fixed by PR #72 but open; #58 (CODEOWNERS, templates) done in PR #74 but open; #59–#62 describe M2 documents later corrected by PRs #70, #71, #75 | Close each issue with a comment linking the PR that resolved it | Assignees: Rabbin Batool (#57, #59), Zain Jamshaid (#58, #60, #61), Ilsa Maryam (#62) | Closed (§5) |
| SCM-04 | Low | M2 PRs #76 (remove fake LLM provider) and #79 (AI usage log) open since 2026-11-22 | Review and merge, or close with a reason, before `m3-baseline` | Zain Jamshaid (author), reviewers | Closed (§5) |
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

## 5. Re-run on the final build (2026-12-07)

Run against `origin/main` at `6efeab1` (after PR #88) and the final pull request from `chore/m3-final-integration`
at `ee6582a`, which integrates #76, #79, #84, #94 and the remaining M3 work (final pull request #95). GitHub data: `docs/records/m3/gqm-metrics.json`
(collected again the same day).

| # | Result at the re-run |
|---|---|
| C1 | **Met since 2026-11-20.** `git log --first-parent --no-merges m2-baseline..origin/main` lists only the four M2 pushes of 2026-11-19/20. All 16 PRs merged since protection had an approval from someone other than the author. 11 of them were also merged by a non-author; #83, #85, #86, #87 (Zain Jamshaid) and #88 (Ilsa Maryam) were merged by their author after a teammate's approval, which branch protection allows. The earlier sentence "9 of 9 … non-author merger" was true for #69–#78 only. |
| C2 | **Met.** 54 of 54 merged PRs have a two-parent merge commit. |
| C3 | **Met.** 5 of 5 M3 feature branches start with a test-only commit (#81, #82, #83, #84, #88). In the final pull request every fix starts with a test-only commit whose failing result is recorded in `docs/records/m3/red-runs.txt` (INS-10, QR-16, QR-05, VV-AN-04). |
| C4 | **Met after a correction.** The check assumed the CI step scans the full history. The CI log shows that on push and pull-request events `gitleaks-action` passes a `--log-opts` range with only the new commits. Commits made before the CI fix (#72) had therefore never been scanned. Corrective action: `workflow_dispatch` and a weekly `schedule` trigger, on which the action scans everything. The first such run (47857788604) scanned 109 commits, no leaks (`docs/records/m3/secret-scan-full-history.txt`). |
| C5 | **Met.** `m3-baseline` tags `d64b6f0`, the merge commit of #95, and was made after that commit's CI run [47865994193](https://github.com/ZainJ5/osint-evidence-pipeline/actions/runs/47865994193) passed (all gates, 839 tests, 99.06 % line coverage). The final build was also green before the merge (run 47859890595). |
| C6 | **Met.** CI applied migrations 001–003 to an empty PostgreSQL 16 database in run 47859890595. |

| ID | Status at the re-run |
|---|---|
| SCM-01 | Closed: corrective action verified (C1) |
| SCM-02 | Closed: `m3-baseline` tags a merge commit whose CI run is green (C5) |
| SCM-03 | Closed: #57 closed with a reference to #72; #59, #60, #62 close with the final pull request |
| SCM-04 | Closed: #76 is marked merged through the final pull request. #79's only commit (`0d5c9ff`) is in `m3-baseline` through it; #79 itself was merged later the same day (`d51bdc4`, no remaining diff) |
| SCM-05 | **Open**: "Automatically delete head branches" is still off; it needs the repository owner to switch it on in Settings |
| SCM-06 (new, Low) | Secret scan covered only new commits, so the SQAP and this audit overstated the control. Closed: full-history scan added and passed (C4) |
| SCM-07 (new, Low) | SQAP §6.1 requires a linked issue (`Closes #n`) on every pull request. Of the 16 PRs merged since protection, 2 close an issue (#77 → #49, #81 → #80). Command: `gh pr list --state merged --json number,closingIssuesReferences`. Corrective action: the final pull request closes the issues it resolves (#48, #59, #60, #62, #89–#92). Preventive action: reviewers check the template's "linked issue" item before approving. Open: compliance can only be shown on later pull requests |
