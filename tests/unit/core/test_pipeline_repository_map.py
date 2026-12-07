import pytest

from pipeline.adapters.fakes import (
    FakeHttpClient,
    HashingEmbedder,
    InMemoryBlobStore,
    in_memory_eraser,
    in_memory_repositories,
)
from pipeline.adapters.rule_claims import RuleBasedClaimProvider
from pipeline.core.collection import factory
from pipeline.core.errors import PipelineError
from pipeline.core.inputs import RunConfig
from pipeline.core.models import AccountLink, Claim, EvidenceNode, ScoreReport, Verdict
from pipeline.core.pipeline import PipelineRun


@pytest.fixture
def pipeline(monkeypatch):
    monkeypatch.setattr(factory, "SOURCE_LIMITS", {})
    repos = in_memory_repositories()
    blobs = InMemoryBlobStore()
    return PipelineRun(
        repos,
        blobs,
        FakeHttpClient({}),
        RuleBasedClaimProvider(),
        in_memory_eraser(repos, blobs),
        HashingEmbedder(),
        RunConfig(min_interval_seconds=0.0),
    )


@pytest.mark.parametrize(
    "cls, attr",
    [
        (EvidenceNode, "evidence_nodes"),
        (AccountLink, "source_accounts"),
        (Claim, "claims"),
        (Verdict, "verdicts"),
        (ScoreReport, "score_reports"),
    ],
)
def test_repository_for_type_resolves_each_result_class(pipeline, cls, attr):
    assert pipeline._repository_for_type(cls) is getattr(pipeline.repos, attr)


def test_repository_for_type_rejects_unknown_class(pipeline):
    with pytest.raises(PipelineError):
        pipeline._repository_for_type(str)
