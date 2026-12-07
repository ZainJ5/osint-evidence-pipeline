"""QR-16: every JSON response of the API validates against the published OpenAPI schema (FR-15)."""

import asyncio
import time
from pathlib import Path

import jsonschema
import pytest
from fastapi.encoders import jsonable_encoder
from fastapi.testclient import TestClient

from pipeline.adapters.fakes import (
    FakeHttpClient,
    HashingEmbedder,
    InMemoryBlobStore,
    in_memory_eraser,
    in_memory_repositories,
)
from pipeline.adapters.rule_claims import RuleBasedClaimProvider
from pipeline.core.errors import ScoringError
from pipeline.core.inputs import CandidateInput, JobRequirementInput, RunConfig
from pipeline.core.pipeline import PipelineRun
from pipeline.interface.api import create_app
from tests.helpers import fixture_routes

SAMPLE_TXT = Path(__file__).resolve().parents[1] / "fixtures" / "resumes" / "sample.txt"
BODY = {
    "candidate": {
        "name": "Octo Developer",
        "email": "octo@example.org",
        "resume_text": "3 years of Python. Codeforces rating 1600. Skills: Rust",
        "handles": {"github": "octo-dev", "codeforces": "octo-dev", "leetcode": "octo-dev"},
    },
    "job": {"id": "backend-1", "title": "Backend Engineer", "text": "", "required_skills": ["Python", "Kubernetes"]},
}


class SchemaChecker:
    """Validates each response against the schema the app publishes for its path, method and status."""

    def __init__(self, client: TestClient):
        self.client = client
        self.openapi = client.get("/openapi.json").json()
        self.checked: set[tuple[str, str]] = set()

    def call(self, method: str, path: str, template: str, expected: int, **kwargs):
        response = self.client.request(method, path, **kwargs)
        assert response.status_code == expected, response.text
        declared = self.openapi["paths"][template][method.lower()]["responses"]
        assert str(expected) in declared, f"{method} {template} does not declare {expected}"
        content = declared[str(expected)].get("content")
        if expected == 204:
            assert content is None and response.content == b""
        else:
            schema = content["application/json"]["schema"]
            assert schema, f"{method} {template} {expected} publishes an empty schema"
            document = {"allOf": [schema], "components": self.openapi["components"]}
            jsonschema.Draft202012Validator(document).validate(response.json())
        self.checked.add((method.lower(), template))
        return response


class _BrokenLLM(RuleBasedClaimProvider):
    def complete(self, prompt, schema):
        return {"unexpected": "shape"}


def _broken_pipeline(repos, blobs) -> PipelineRun:
    """Collects and freezes, then fails at claim extraction: the run is 'failed' and resumable."""
    return PipelineRun(
        repos,
        blobs,
        FakeHttpClient(fixture_routes()),
        _BrokenLLM(),
        in_memory_eraser(repos, blobs),
        HashingEmbedder(),
        RunConfig(min_interval_seconds=0.0),
    )


async def _failed_run(system) -> str:
    _, repos, blobs, _ = system
    with pytest.raises(ScoringError):
        await _broken_pipeline(repos, blobs).execute(*_inputs())
    [run] = [r for r in repos.runs.list_by() if r.status == "failed"]
    return run.id


def _inputs():
    candidate = CandidateInput(**BODY["candidate"])
    job = JobRequirementInput(**{**BODY["job"], "required_skills": tuple(BODY["job"]["required_skills"])})
    return candidate, job


@pytest.fixture
def checker(system):
    with TestClient(create_app(system[0], storage="memory")) as client:
        yield SchemaChecker(client)


def _wait_until_finished(checker: SchemaChecker, run_id: str) -> dict:
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        detail = checker.call("GET", f"/runs/{run_id}", "/runs/{run_id}", 200).json()
        if detail["run"]["status"] != "running":
            return detail
        time.sleep(0.05)
    raise AssertionError("background run did not finish")


def test_every_success_response_matches_the_published_schema(checker, system):
    failed_run = asyncio.run(_failed_run(system))
    checker.call("GET", "/health", "/health", 200)
    with SAMPLE_TXT.open("rb") as resume:
        checker.call("POST", "/resumes/parse", "/resumes/parse", 200, files={"file": ("sample.txt", resume)})
    report = checker.call("POST", "/runs", "/runs", 200, json=BODY).json()
    run_id = checker.call("POST", "/runs/start", "/runs/start", 202, json=BODY).json()["run_id"]
    detail = _wait_until_finished(checker, run_id)
    checker.call("GET", "/runs", "/runs", 200)
    snapshot_id = detail["snapshots"][0]["id"]
    checker.call("GET", f"/snapshots/{snapshot_id}/raw", "/snapshots/{snapshot_id}/raw", 200)
    checker.call("POST", f"/runs/{report['run_id']}/replay", "/runs/{run_id}/replay", 200)
    checker.call("GET", f"/runs/{report['run_id']}/report", "/runs/{run_id}/report", 200)
    checker.call("POST", f"/runs/{failed_run}/resume", "/runs/{run_id}/resume", 200)
    checker.call("DELETE", f"/candidates/{report['candidate_id']}", "/candidates/{candidate_id}", 204)

    published = {(method, path) for path, item in checker.openapi["paths"].items() for method in item}
    assert published == checker.checked  # a new endpoint must be added here too


def test_every_error_response_has_the_code_and_message_shape(checker):
    error = checker.openapi["components"]["schemas"]["ErrorOut"]
    assert set(error["required"]) == {"code", "message"}
    missing = "/runs/no-such-run"
    assert checker.call("GET", missing, "/runs/{run_id}", 404).json()["code"] == "RUN_NOT_FOUND"
    assert checker.call("GET", f"{missing}/report", "/runs/{run_id}/report", 404).json()["code"] == "REPORT_NOT_FOUND"
    assert checker.call("POST", f"{missing}/replay", "/runs/{run_id}/replay", 404).json()["code"] == "RUN_NOT_FOUND"
    assert checker.call("POST", f"{missing}/resume", "/runs/{run_id}/resume", 404).json()["code"] == "RUN_NOT_FOUND"
    raw = checker.call("GET", "/snapshots/none/raw", "/snapshots/{snapshot_id}/raw", 404)
    assert raw.json()["code"] == "NOT_FOUND"
    gone = checker.call("DELETE", "/candidates/none", "/candidates/{candidate_id}", 404)
    assert gone.json()["code"] == "CANDIDATE_NOT_FOUND"
    bad_email = {**BODY, "candidate": {**BODY["candidate"], "email": "not-an-email"}}
    assert checker.call("POST", "/runs", "/runs", 422, json=bad_email).json()["code"] == "VALIDATION_ERROR"
    no_name = {**BODY, "candidate": {k: v for k, v in BODY["candidate"].items() if k != "name"}}
    invalid = checker.call("POST", "/runs/start", "/runs/start", 422, json=no_name).json()
    assert invalid["code"] == "VALIDATION_ERROR" and "name" in invalid["message"]
    finished = checker.call("POST", "/runs", "/runs", 200, json=BODY).json()["run_id"]
    not_resumable = checker.call("POST", f"/runs/{finished}/resume", "/runs/{run_id}/resume", 422)
    assert not_resumable.json()["code"] == "RUN_NOT_RESUMABLE"
    other_job = {**BODY, "job": {**BODY["job"], "required_skills": ["Go"]}}
    assert checker.call("POST", "/runs/start", "/runs/start", 409, json=other_job).json()["code"] == "JOB_CONFLICT"
    unreadable = checker.call("POST", "/resumes/parse", "/resumes/parse", 422, files={"file": ("cv.exe", b"MZ")})
    assert unreadable.json()["code"]


def test_a_failing_dependency_is_reported_as_502_with_the_error_shape():
    pipeline = _broken_pipeline(in_memory_repositories(), InMemoryBlobStore())
    with TestClient(create_app(pipeline, storage="memory")) as client:
        response = SchemaChecker(client).call("POST", "/runs", "/runs", 502, json=BODY)
    assert response.json()["code"] == "LLM_BAD_OUTPUT"


def test_response_models_keep_every_field_the_queries_return(checker):
    run_id = checker.call("POST", "/runs", "/runs", 200, json=BODY).json()["run_id"]
    queries = checker.client.app.state.runtime.queries
    detail = checker.call("GET", f"/runs/{run_id}", "/runs/{run_id}", 200).json()
    assert detail == jsonable_encoder(queries.run_detail(run_id))
    assert checker.call("GET", "/runs", "/runs", 200).json() == jsonable_encoder(queries.list_runs())
    snapshot_id = detail["snapshots"][0]["id"]
    raw = checker.call("GET", f"/snapshots/{snapshot_id}/raw", "/snapshots/{snapshot_id}/raw", 200).json()
    assert raw == jsonable_encoder(queries.snapshot_raw(snapshot_id))
