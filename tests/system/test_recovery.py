"""QR-05 recoverability: a run interrupted after its snapshots were frozen is finished from those snapshots after a
restart, without fetching again, and gives the same evidence and score as an uninterrupted run."""

import asyncio

import pytest

from pipeline.adapters.fakes import (
    FakeHttpClient,
    HashingEmbedder,
    InMemoryBlobStore,
    in_memory_eraser,
    in_memory_repositories,
)
from pipeline.adapters.rule_claims import RuleBasedClaimProvider
from pipeline.core.errors import ValidationError
from pipeline.core.inputs import RunConfig
from pipeline.core.pipeline import PipelineRun
from tests.helpers import fixture_routes


def _pipeline(repos, blobs, http) -> PipelineRun:
    return PipelineRun(
        repos,
        blobs,
        http,
        RuleBasedClaimProvider(),
        in_memory_eraser(repos, blobs),
        HashingEmbedder(),
        RunConfig(min_interval_seconds=0.0),
    )


async def _killed(*_args, **_kwargs):
    raise asyncio.CancelledError  # what the process sees when it is stopped mid-stage (not an Exception)


async def _interrupt_during_extraction(repos, blobs, candidate, job, run_id):
    pipeline = _pipeline(repos, blobs, FakeHttpClient(fixture_routes()))
    pipeline._extractor.extract_run = _killed  # pylint: disable=protected-access
    with pytest.raises(asyncio.CancelledError):
        await pipeline.execute(candidate, job, run_id=run_id)


async def test_run_killed_during_extraction_resumes_from_its_snapshots_without_fetching(candidate, job):
    reference = await _pipeline(
        in_memory_repositories(), InMemoryBlobStore(), FakeHttpClient(fixture_routes())
    ).execute(candidate, job, run_id="run-1")
    repos, blobs = in_memory_repositories(), InMemoryBlobStore()
    await _interrupt_during_extraction(repos, blobs, candidate, job, "run-1")
    assert repos.runs.get("run-1").status == "running" and repos.evidence_nodes.list_by() == []

    offline = FakeHttpClient({})
    restarted = _pipeline(repos, blobs, offline)  # a new process: same stores, nothing in memory
    report = await restarted.resume("run-1")

    assert offline.calls == []
    run = repos.runs.get("run-1")
    assert run.status == "done" and run.finished_at is not None
    assert report.total == reference.total
    assert [(c.name, c.value) for c in report.components] == [(c.name, c.value) for c in reference.components]
    assert repos.score_reports.get("run-1") == report
    replayed = await restarted.replay("run-1")
    assert replayed.evidence_identical and replayed.score_identical


async def test_resumed_run_has_the_same_evidence_as_an_uninterrupted_run(candidate, job):
    clean_repos = in_memory_repositories()
    await _pipeline(clean_repos, InMemoryBlobStore(), FakeHttpClient(fixture_routes())).execute(
        candidate, job, run_id="run-1"
    )
    repos, blobs = in_memory_repositories(), InMemoryBlobStore()
    await _interrupt_during_extraction(repos, blobs, candidate, job, "run-1")

    await _pipeline(repos, blobs, FakeHttpClient({})).resume("run-1")

    def evidence(r):
        return {(n.id, n.snapshot_id, n.kind, n.locator) for n in r.evidence_nodes.list_by(run_id="run-1")}

    assert evidence(repos) == evidence(clean_repos) != set()


async def test_run_interrupted_before_its_snapshots_were_frozen_cannot_be_resumed(candidate, job):
    repos, blobs = in_memory_repositories(), InMemoryBlobStore()
    pipeline = _pipeline(repos, blobs, FakeHttpClient(fixture_routes()))
    pipeline._runner.run = _killed  # pylint: disable=protected-access
    with pytest.raises(asyncio.CancelledError):
        await pipeline.execute(candidate, job, run_id="run-1")

    with pytest.raises(ValidationError) as caught:
        await _pipeline(repos, blobs, FakeHttpClient({})).resume("run-1")
    assert caught.value.code == "RUN_NOT_RESUMABLE"


async def test_finished_and_unknown_runs_cannot_be_resumed(candidate, job):
    pipeline = _pipeline(in_memory_repositories(), InMemoryBlobStore(), FakeHttpClient(fixture_routes()))
    report = await pipeline.execute(candidate, job)
    with pytest.raises(ValidationError) as finished:
        await pipeline.resume(report.run_id)
    with pytest.raises(ValidationError) as unknown:
        await pipeline.resume("no-such-run")
    assert (finished.value.code, unknown.value.code) == ("RUN_NOT_RESUMABLE", "RUN_NOT_FOUND")


async def test_a_run_still_in_progress_in_this_process_is_not_resumed_twice(candidate, job):
    repos, blobs = in_memory_repositories(), InMemoryBlobStore()
    pipeline = _pipeline(repos, blobs, FakeHttpClient(fixture_routes()))
    extracting, release = asyncio.Event(), asyncio.Event()
    extract = pipeline._extractor.extract_run  # pylint: disable=protected-access

    async def slow_extract(*args, **kwargs):
        extracting.set()
        await release.wait()
        return await extract(*args, **kwargs)

    pipeline._extractor.extract_run = slow_extract  # pylint: disable=protected-access
    running = asyncio.create_task(pipeline.execute(candidate, job, run_id="run-1"))
    await extracting.wait()

    with pytest.raises(ValidationError) as caught:
        await pipeline.resume("run-1")
    release.set()
    await running

    assert caught.value.code == "RUN_IN_PROGRESS"
    assert repos.runs.get("run-1").status == "done"
