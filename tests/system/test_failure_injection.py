import asyncio
import threading

import pytest

from pipeline.adapters.fakes import (
    FakeHttpClient,
    HashingEmbedder,
    InMemoryBlobStore,
    in_memory_eraser,
    in_memory_repositories,
)
from pipeline.adapters.rule_claims import RuleBasedClaimProvider
from pipeline.core.errors import ScoringError
from pipeline.core.inputs import RunConfig
from pipeline.core.models import ScoreReport
from pipeline.core.pipeline import PipelineRun
from tests.helpers import fixture_routes


class BrokenLLM(RuleBasedClaimProvider):
    """Always answers with output that is not {'claims': [...]}."""

    def complete(self, prompt, schema):
        return {"unexpected": "shape"}


class FlakyLLM(RuleBasedClaimProvider):
    """Gives unusable output on its first call only, then behaves normally."""

    def __init__(self):
        self._lock = threading.Lock()
        self._calls = 0

    def complete(self, prompt, schema):
        with self._lock:
            self._calls += 1
            first_call = self._calls == 1
        if first_call:
            return {"unexpected": "shape"}
        return super().complete(prompt, schema)


def _build(llm):
    repos = in_memory_repositories()
    blobs = InMemoryBlobStore()
    pipeline = PipelineRun(
        repos,
        blobs,
        FakeHttpClient(fixture_routes()),
        llm,
        in_memory_eraser(repos, blobs),
        HashingEmbedder(),
        RunConfig(min_interval_seconds=0.0),
    )
    return pipeline, repos


async def test_unusable_llm_output_fails_the_run_with_a_stable_error_code(candidate, job):
    pipeline, repos = _build(BrokenLLM())

    with pytest.raises(ScoringError) as caught:
        await pipeline.execute(candidate, job)

    assert caught.value.code == "LLM_BAD_OUTPUT"
    [run] = repos.runs.list_by()
    assert run.status == "failed"
    assert run.finished_at is not None
    assert repos.score_reports.list_by() == []


async def test_concurrent_runs_one_failing_does_not_disturb_the_other(candidate, job):
    pipeline, repos = _build(FlakyLLM())

    results = await asyncio.gather(
        pipeline.execute(candidate, job), pipeline.execute(candidate, job), return_exceptions=True
    )

    failures = [r for r in results if isinstance(r, ScoringError)]
    reports = [r for r in results if isinstance(r, ScoreReport)]
    assert len(failures) == 1
    assert len(reports) == 1
    assert sorted(run.status for run in repos.runs.list_by()) == ["done", "failed"]
    assert repos.score_reports.get(reports[0].run_id) is not None
