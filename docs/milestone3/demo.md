# Milestone 3 live demo script

Target length: 12 minutes, then individual Q&A. The demo runs the submitted build (the `m3-baseline` tag) from a
clean clone. Every step below was rehearsed on the integrated M3 build on 2026-12-07; the results quoted are from
that rehearsal.

## Before the session (once, about 10 minutes)

```powershell
git clone https://github.com/ZainJ5/osint-evidence-pipeline; cd osint-evidence-pipeline
git checkout m3-baseline
python -m venv .venv; .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
docker compose up -d --wait            # PostgreSQL 16 and MinIO, both report Healthy
Get-Content .env.example | ForEach-Object { if ($_ -match '^([A-Z_]+)=(.*)$') { Set-Item "env:$($matches[1])" $matches[2] } }
$env:GITHUB_TOKEN = "<a read-only token>"   # without it GitHub allows 60 requests per hour
python -m pipeline.adapters.migrate    # "applied 2 migration(s): 001_initial, 002_ui_support"
pytest -m integration -q               # 11 passed (about 20 s): the real storage works on this laptop
```

Then start the two processes in separate terminals:

```powershell
uvicorn pipeline.interface.api:app                  # API on http://localhost:8000
cd ui; npm install; npm run dev                     # UI on http://localhost:3000
```

Fallback if the network or GitHub fails during the session: show a run that was completed before the session (it is
stored in PostgreSQL), and its replay, which needs no network.

## Running order

| # | Min | Presenter | What to show | Expected result |
|---|---|---|---|---|
| 1 | 1 | Zain Jamshaid (integrator) | The problem, the five modules, the ESRC pipeline order; `README.md` architecture | — |
| 2 | 3 | Ilsa Maryam | UI **New analysis**: upload a resume, check the detected handles and claims, enter the job skills, start | Live stage timeline: collect, freeze, extract, resolve, match, verify, score |
| 3 | 2 | Zain Jamshaid | While it runs: concurrent collection from GitHub, Codeforces and LeetCode, the per-source rate limiter (one semaphore and lock per event loop, PR #83), the factory registry | Run finishes `done` (or `partial` if a source fails, which is the designed behaviour) |
| 4 | 2 | Ilsa Maryam | Run page: identity decisions with confidence and rationale, every claim with its verdict and the evidence it cites, score breakdown | Total score 0–100 with weighted components |
| 5 | 2 | Rabbin Batool | Snapshots tab: raw frozen response, SHA-256 verified on read. Then `POST /runs/{id}/replay` in `/docs` | `evidence_identical: true`, `score_identical: true`, about 1 s, no network |
| 6 | 1 | Zain Jamshaid | Requirement coverage and vector search: NFR-03 measured 4.9 ms median for top-10 over 10,000 vectors (`docs/records/m3/performance.txt`) | — |
| 7 | 1 | Rabbin Batool | `DELETE /candidates/{id}` in `/docs`, then `GET /runs/{id}/report` | `204`, then `404` |
| 8 | — | all | CI history on GitHub Actions, the M3 pull requests (failing test first, then the change) | — |

## Same flow without the UI (API only)

Use this if the UI cannot start. Body as in the README example.

```powershell
$run = Invoke-RestMethod -Method Post http://localhost:8000/runs -ContentType application/json -InFile demo-run.json
$run.total                                                         # e.g. 62.92
Invoke-RestMethod -Method Post "http://localhost:8000/runs/$($run.run_id)/replay" | Select-Object evidence_identical, score_identical
Invoke-WebRequest -Method Delete "http://localhost:8000/candidates/$($run.candidate_id)" | Select-Object StatusCode   # 204
```

Rehearsal result (2026-12-07, one public GitHub profile, 4 required skills, real GitHub API with a token): the run
took 93 s and scored 62.92; the replay took 1.4 s with both flags true; the delete returned 204 and the report then
returned 404.

## Q&A ownership

Each member answers for the modules and quality activities they own (`README.md`, `.github/CODEOWNERS`).

| Member | Construction (SE423) | Quality (SE431) |
|---|---|---|
| Zain Jamshaid | M1 Source Collection, M4 Semantic Matching; M3 integration; rate-limiter fix (PR #83); NFR-03 test and vector-search refactoring (PR #84); duplicate claim extractor removed (PR #76) | Fagan inspection moderator (M2); GQM programme (PR #85); SCM audit (PR #86) |
| Rabbin Batool | M2 Snapshot Store & Evidence Extraction, interface layer, persistence, CI; repository contract test (PR #82) | Static analysis (M2); black-box test execution; final risk register; final audit and CAPA closure |
| Ilsa Maryam | M3 Identity Resolution, M5 Claim Verification & Scoring; refactorings S1 (PR #81) and S2; failure-injection tests | V&V plan (M2); white-box test execution; final SQAP |
