"""Request and response bodies of the REST API. FastAPI publishes them as the OpenAPI schema (QR-16)."""

from typing import Any

from pydantic import BaseModel, Field


class CandidateBody(BaseModel):
    """Candidate part of a run request."""

    name: str
    email: str
    resume_text: str
    handles: dict[str, str] = Field(default_factory=dict, examples=[{"github": "octocat"}])


class JobBody(BaseModel):
    """Job part of a run request."""

    id: str
    title: str
    text: str = ""
    required_skills: list[str]


class RunBody(BaseModel):
    """Request body for POST /runs and POST /runs/start."""

    candidate: CandidateBody
    job: JobBody


class ErrorOut(BaseModel):
    """Every error response: a stable code (e.g. RUN_NOT_FOUND, JOB_CONFLICT) and a readable message."""

    code: str
    message: str


class ComponentOut(BaseModel):
    """Score component in a response."""

    name: str
    weight: float
    value: float
    evidence_node_ids: list[str]


class VerdictOut(BaseModel):
    """Claim verdict in a response."""

    claim_id: str
    label: str
    evidence_node_ids: list[str]
    rationale: str


class ReportOut(BaseModel):
    """Score report response."""

    run_id: str
    candidate_id: str
    job_id: str
    total: float
    components: list[ComponentOut]
    verdicts: list[VerdictOut]


class ReplayOut(BaseModel):
    """Replay response."""

    report: ReportOut
    evidence_identical: bool
    score_identical: bool


class HealthOut(BaseModel):
    """GET /health."""

    status: str
    storage: str
    extractor: str


class ParsedClaimOut(BaseModel):
    """A claim the run would extract from the resume (nothing is stored)."""

    text: str
    kind: str
    subject: str
    years: float | None
    rating: int | None
    solved: int | None


class ResumeParseOut(BaseModel):
    """POST /resumes/parse: the resume text and what intake detected in it."""

    filename: str | None
    text: str
    name: str | None
    email: str | None
    handles: dict[str, str]
    links: list[str]
    claims: list[ParsedClaimOut]
    extractor: str


class RunStartedOut(BaseModel):
    """POST /runs/start."""

    run_id: str


class RunSummaryOut(BaseModel):
    """One row of GET /runs."""

    run_id: str
    candidate_id: str
    candidate_name: str | None
    job_id: str
    job_title: str | None
    status: str
    started_at: str
    finished_at: str | None
    total: float | None
    sources: list[str]


class FailureOut(BaseModel):
    """A source that failed during collection."""

    source: str
    code: str


class RunOut(BaseModel):
    """Run record in the run detail."""

    id: str
    status: str
    stage: str
    started_at: str
    finished_at: str | None
    failures: list[FailureOut]
    config: dict[str, Any]


class ProgressEventOut(BaseModel):
    """A stage start or finish event (kept in memory while the process runs)."""

    stage: str
    status: str
    at: str
    detail: dict[str, Any]


class CandidateOut(BaseModel):
    """Candidate in the run detail; the email address is masked."""

    id: str
    name: str
    email_masked: str
    handles: dict[str, str]
    resume_text: str


class JobOut(BaseModel):
    """Job in the run detail."""

    id: str
    title: str
    text: str
    required_skills: list[str]


class AccountOut(BaseModel):
    """Identity resolution result for one source account."""

    source: str
    handle: str
    profile_url: str
    confidence: float
    linked: bool
    rationale: list[str]


class SnapshotOut(BaseModel):
    """Metadata of a frozen raw response."""

    id: str
    source: str
    handle: str
    endpoint: str
    sha256: str
    size: int
    fetched_at: str


class EvidenceOut(BaseModel):
    """Evidence node with the snapshot and JSON locator it came from."""

    id: str
    snapshot_id: str
    source: str
    handle: str
    kind: str
    value: dict[str, Any]
    locator: str
    linked: bool


class ClaimVerdictOut(BaseModel):
    """Verdict attached to a claim in the run detail."""

    label: str
    rationale: str
    evidence_node_ids: list[str]


class ClaimOut(BaseModel):
    """Claim in the run detail, with its verdict once the run verified it."""

    id: str
    text: str
    kind: str
    subject: str
    years: float | None
    rating: int | None
    solved: int | None
    verdict: ClaimVerdictOut | None


class MatchOut(BaseModel):
    """Required skill and the evidence that covers it."""

    skill: str
    covered: bool
    similarity: float
    node_ids: list[str]


class ReportComponentOut(BaseModel):
    """Score component with its label, formula and share of the total."""

    name: str
    label: str
    weight: float
    value: float
    contribution: float
    formula: str
    evidence_node_ids: list[str]


class RunReportOut(BaseModel):
    """Score report in the run detail."""

    total: float
    components: list[ReportComponentOut]


class RunDetailOut(BaseModel):
    """GET /runs/{run_id}: everything the run produced, for the web UI."""

    run: RunOut
    progress: list[ProgressEventOut]
    candidate: CandidateOut
    job: JobOut
    accounts: list[AccountOut]
    snapshots: list[SnapshotOut]
    evidence: list[EvidenceOut]
    claims: list[ClaimOut]
    matches: list[MatchOut]
    coverage: float
    report: RunReportOut | None


class SnapshotRawOut(BaseModel):
    """GET /snapshots/{snapshot_id}/raw: the hash-verified payload, parsed as JSON when possible."""

    snapshot: SnapshotOut
    verified: bool
    payload: Any
