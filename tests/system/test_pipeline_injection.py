from pipeline.adapters.fakes import (
    FakeHttpClient,
    HashingEmbedder,
    InMemoryBlobStore,
    in_memory_eraser,
    in_memory_repositories,
)
from pipeline.adapters.rule_claims import RuleBasedClaimProvider
from pipeline.core.inputs import RunConfig
from pipeline.core.matching.matcher import RequirementMatcher
from pipeline.core.matching.normalizer import SkillNormalizer
from pipeline.core.pipeline import PipelineRun
from pipeline.core.scoring.rules import default_rules
from pipeline.core.scoring.verifier import ClaimVerifier
from tests.helpers import fixture_routes


class SpyMatcher(RequirementMatcher):
    def __init__(self):
        super().__init__(SkillNormalizer())
        self.calls = 0

    def match(self, job, nodes):
        self.calls += 1
        return super().match(job, nodes)


class SpyVerifier(ClaimVerifier):
    def __init__(self):
        super().__init__(default_rules(SkillNormalizer()))
        self.calls = 0

    def verify_all(self, claims, evidence, run_id):
        self.calls += 1
        return super().verify_all(claims, evidence, run_id)


def _pipeline(**injected):
    repos = in_memory_repositories()
    blobs = InMemoryBlobStore()
    return PipelineRun(
        repos,
        blobs,
        FakeHttpClient(fixture_routes()),
        RuleBasedClaimProvider(),
        in_memory_eraser(repos, blobs),
        HashingEmbedder(),
        RunConfig(min_interval_seconds=0.0),
        **injected,
    )


async def test_injected_matcher_is_used_by_the_run(candidate, job):
    spy = SpyMatcher()
    await _pipeline(matcher=spy).execute(candidate, job)
    assert spy.calls == 1


async def test_injected_verifier_is_used_by_the_run(candidate, job):
    spy = SpyVerifier()
    await _pipeline(verifier=spy).execute(candidate, job)
    assert spy.calls == 1
