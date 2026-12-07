"""REST API (FR-15, docs/api-contract.md): thin entry points that call the orchestrator. No business logic here."""

import asyncio
import os
import uuid
from contextlib import asynccontextmanager
from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Query, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from pipeline.adapters.resume_reader import MAX_BYTES, read_resume
from pipeline.core.errors import PipelineError, ValidationError
from pipeline.core.inputs import CandidateInput, JobRequirementInput
from pipeline.core.intake import detect_email, detect_handles, extract_links, guess_name
from pipeline.core.log import configure_logging
from pipeline.core.queries import RunProgress, RunQueries
from pipeline.interface.composition import build_pipeline, storage_name
from pipeline.interface.schemas import (
    ErrorOut,
    HealthOut,
    ReplayOut,
    ReportOut,
    ResumeParseOut,
    RunBody,
    RunDetailOut,
    RunStartedOut,
    RunSummaryOut,
    SnapshotRawOut,
)

CONFLICT_CODES = {"JOB_CONFLICT", "HASH_MISMATCH", "RUN_IN_PROGRESS"}
CLAIM_FIELDS = ("text", "kind", "subject", "years", "rating", "solved")

# Error responses each route can give; every error body is ErrorOut (QR-16).
INVALID = {422: {"model": ErrorOut, "description": "Invalid request or input"}}
NOT_FOUND = {404: {"model": ErrorOut, "description": "Not found"}}
CONFLICT = {409: {"model": ErrorOut, "description": "Job id conflict, run in progress or snapshot hash mismatch"}}
UPSTREAM = {502: {"model": ErrorOut, "description": "A dependency failed, e.g. the claim extractor"}}


def _inputs(body: RunBody) -> tuple[CandidateInput, JobRequirementInput]:
    candidate = CandidateInput(**body.candidate.model_dump())
    job = JobRequirementInput(**{**body.job.model_dump(), "required_skills": tuple(body.job.required_skills)})
    return candidate, job


def _status(exc: PipelineError) -> int:
    if exc.code in CONFLICT_CODES:
        return 409
    if exc.code.endswith("NOT_FOUND"):
        return 404
    return 422 if isinstance(exc, ValidationError) else 502


class Runtime:
    """What the endpoints share: the pipeline, the read side, run progress and the background runs."""

    def __init__(self, pipeline, storage: str):
        self.pipeline = pipeline
        self.storage = storage
        self.progress = RunProgress()
        self.queries = RunQueries(pipeline.repos, pipeline.snapshot_store, self.progress)
        self._tasks: set[asyncio.Task] = set()  # strong references, so background runs are not garbage-collected

    async def start(self, candidate: CandidateInput, job: JobRequirementInput) -> str:
        self.pipeline.register_job(job)  # JOB_CONFLICT is answered now, not discovered by the background run
        run_id = str(uuid.uuid4())
        task = asyncio.create_task(self.pipeline.execute(candidate, job, run_id=run_id, observer=self.progress))
        self._tasks.add(task)
        task.add_done_callback(self._forget)
        await asyncio.sleep(0)  # the run writes its record before its first await, so the id is readable at once
        return run_id

    def _forget(self, task: asyncio.Task) -> None:
        self._tasks.discard(task)
        if not task.cancelled():
            task.exception()  # already logged and recorded as a failed run; retrieved so asyncio does not warn

    async def close(self) -> None:
        for task in list(self._tasks):
            task.cancel()
        await self.pipeline.aclose()  # INS-11: release the HTTP connection pool


def _runtime(request: Request) -> Runtime:
    return request.app.state.runtime


App = Annotated[Runtime, Depends(_runtime)]
router = APIRouter()


@router.get("/health", response_model=HealthOut)
async def health(rt: App):
    return {"status": "ok", "storage": rt.storage, "extractor": rt.pipeline.extractor_name}


@router.post("/resumes/parse", response_model=ResumeParseOut, responses={**INVALID, **UPSTREAM})
async def parse_resume(rt: App, file: UploadFile):
    text = read_resume(file.filename or "", await file.read(MAX_BYTES + 1))
    claims = await asyncio.to_thread(rt.pipeline.preview_claims, text)  # a real LLM call must not block the loop
    return {
        "filename": file.filename,
        "text": text,
        "name": guess_name(text),
        "email": detect_email(text),
        "handles": detect_handles(text),
        "links": extract_links(text),
        "claims": [{f: getattr(c, f) for f in CLAIM_FIELDS} for c in claims],
        "extractor": rt.pipeline.extractor_name,
    }


@router.post("/runs", response_model=ReportOut, responses={**INVALID, **CONFLICT, **UPSTREAM})
async def run(rt: App, body: RunBody):
    return asdict(await rt.pipeline.execute(*_inputs(body)))


@router.post("/runs/start", status_code=202, response_model=RunStartedOut, responses={**INVALID, **CONFLICT})
async def start_run(rt: App, body: RunBody):
    return {"run_id": await rt.start(*_inputs(body))}


@router.get("/runs", response_model=list[RunSummaryOut], responses=INVALID)
async def list_runs(rt: App, limit: int = Query(50, ge=1, le=500)):
    return rt.queries.list_runs(limit)


@router.get("/runs/{run_id}", response_model=RunDetailOut, responses={**INVALID, **NOT_FOUND})
async def run_detail(rt: App, run_id: str):
    return rt.queries.run_detail(run_id)


@router.get(
    "/snapshots/{snapshot_id}/raw", response_model=SnapshotRawOut, responses={**INVALID, **NOT_FOUND, **CONFLICT}
)
async def snapshot_raw(rt: App, snapshot_id: str):
    return rt.queries.snapshot_raw(snapshot_id)


@router.post(
    "/runs/{run_id}/replay", response_model=ReplayOut, responses={**INVALID, **NOT_FOUND, **CONFLICT, **UPSTREAM}
)
async def replay(rt: App, run_id: str):
    return asdict(await rt.pipeline.replay(run_id))


@router.post(
    "/runs/{run_id}/resume", response_model=ReportOut, responses={**INVALID, **NOT_FOUND, **CONFLICT, **UPSTREAM}
)
async def resume(rt: App, run_id: str):
    """Finish a run stopped after its snapshots were frozen (e.g. by a restart), without fetching again (QR-05)."""
    return asdict(await rt.pipeline.resume(run_id, observer=rt.progress))


@router.get("/runs/{run_id}/report", response_model=ReportOut, responses={**INVALID, **NOT_FOUND})
async def report(rt: App, run_id: str):
    found = rt.pipeline.report(run_id)
    if found is None:
        raise ValidationError("report not found", code="REPORT_NOT_FOUND", context={"run_id": run_id})
    return asdict(found)


@router.delete("/candidates/{candidate_id}", status_code=204, responses={**INVALID, **NOT_FOUND})
async def delete_candidate(rt: App, candidate_id: str):
    rt.pipeline.delete_candidate(candidate_id)


async def _pipeline_error(_request, exc: PipelineError):
    return JSONResponse(status_code=_status(exc), content={"code": exc.code, "message": exc.message})


async def _request_error(_request, exc: RequestValidationError):
    """Malformed requests get the same ErrorOut body as every other error."""
    problems = "; ".join(f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in exc.errors())
    return JSONResponse(status_code=422, content={"code": "VALIDATION_ERROR", "message": problems})


def create_app(pipeline=None, storage: str | None = None) -> FastAPI:
    configure_logging()
    runtime = Runtime(pipeline or build_pipeline(), storage or storage_name())

    @asynccontextmanager
    async def lifespan(_app):
        yield
        await runtime.close()

    application = FastAPI(title="OSINT Evidence Pipeline", version="0.3.0", lifespan=lifespan)
    application.state.runtime = runtime
    application.state.pipeline = runtime.pipeline
    origins = [o.strip() for o in os.environ.get("UI_ORIGINS", "http://localhost:3000").split(",") if o.strip()]
    application.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"])
    application.add_exception_handler(PipelineError, _pipeline_error)
    application.add_exception_handler(RequestValidationError, _request_error)
    application.include_router(router)
    return application


app = create_app()
