"""White-box basis-path tests added at M3 (V&V plan section 9; static-analysis recommendation R-3).

Design, CFGs and path lists: docs/milestone3/whitebox-test-design-m3.md.
CandidateInput.__post_init__: V(G) = 7 (WB-INP-01..07, plus WB-INP-08..11 for compound predicates).
JobRequirementInput.__post_init__: V(G) = 4 (WB-INP-12..15, plus WB-INP-16..18).
_check_number: V(G) = 3 (WB-INP-19..21, plus WB-INP-22..25).
RatingClaimRule.verify: V(G) = 4 (WB-SCO-12..15, plus WB-SCO-16..19).
PipelineRun.resume: V(G) = 5 (WB-REC-01..05, plus WB-REC-06..07).
"""

import asyncio
import math
from datetime import datetime, timezone

import pytest

from pipeline.adapters.fakes import (
    FakeHttpClient,
    HashingEmbedder,
    InMemoryBlobStore,
    in_memory_eraser,
    in_memory_repositories,
)
from pipeline.adapters.rule_claims import RuleBasedClaimProvider
from pipeline.core.errors import ScoringError, ValidationError
from pipeline.core.inputs import CandidateInput, JobRequirementInput, RunConfig, _check_number
from pipeline.core.models import Claim, EvidenceNode, RunRecord
from pipeline.core.pipeline import PipelineRun
from pipeline.core.scoring.rules import RatingClaimRule
from tests.helpers import fixture_routes

NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)


def field_of(error) -> str:
    return error.value.context["field"]


# --- CandidateInput.__post_init__ (FR-01) -------------------------------------------------------------------------


def candidate(**overrides) -> CandidateInput:
    values = {"name": "Octo Dev", "email": "octo@example.org", "resume_text": "Python", "handles": {}}
    return CandidateInput(**{**values, **overrides})


def test_wb_inp_01_empty_name_is_rejected():
    """WB-INP-01, P1: 1-2-X."""
    with pytest.raises(ValidationError) as error:
        candidate(name="")
    assert field_of(error) == "name"


def test_wb_inp_02_invalid_email_is_rejected():
    """WB-INP-02, P2: 1-3-4-X."""
    with pytest.raises(ValidationError) as error:
        candidate(email="octo.example.org")
    assert field_of(error) == "email"


def test_wb_inp_03_empty_resume_is_rejected():
    """WB-INP-03, P3: 1-3-5-6-X."""
    with pytest.raises(ValidationError) as error:
        candidate(resume_text="")
    assert field_of(error) == "resume_text"


def test_wb_inp_04_no_handles_is_valid():
    """WB-INP-04, P4: 1-3-5-7-X. The loop body is never entered."""
    assert candidate().handles == {}


def test_wb_inp_05_unknown_source_is_rejected():
    """WB-INP-05, P5: 1-3-5-7-8-9-X."""
    with pytest.raises(ValidationError) as error:
        candidate(handles={"gitlab": "octo"})
    assert field_of(error) == "handles"


def test_wb_inp_06_invalid_handle_is_rejected():
    """WB-INP-06, P6: 1-3-5-7-8-10-11-X."""
    with pytest.raises(ValidationError) as error:
        candidate(handles={"github": "-octo"})
    assert field_of(error) == "handles.github"


def test_wb_inp_07_one_valid_handle_passes_the_loop_once():
    """WB-INP-07, P7: 1-3-5-7-8-10-7-X."""
    assert candidate(handles={"github": "octo-dev"}).handles == {"github": "octo-dev"}


@pytest.mark.parametrize(
    "name",
    ["   ", "x" * 201],
    ids=["WB-INP-08 blank after strip", "WB-INP-09 longer than 200"],
)
def test_wb_inp_08_09_other_conditions_of_the_name_predicate(name):
    """WB-INP-08/09, N1 condition coverage: `not name.strip()` and `len(name) > 200` each true alone."""
    with pytest.raises(ValidationError) as error:
        candidate(name=name)
    assert field_of(error) == "name"


def test_wb_inp_10_resume_over_the_limit_is_rejected():
    """WB-INP-10, N5 condition coverage: `len(resume_text) > MAX_RESUME_CHARS` true alone."""
    with pytest.raises(ValidationError) as error:
        candidate(resume_text="x" * 50_001)
    assert field_of(error) == "resume_text"


def test_wb_inp_11_missing_handle_value_is_rejected_not_crashed():
    """WB-INP-11, N10 `handle or ""`: a None handle is checked as an empty string."""
    with pytest.raises(ValidationError) as error:
        candidate(handles={"github": None})
    assert field_of(error) == "handles.github"


# --- JobRequirementInput.__post_init__ (FR-10) --------------------------------------------------------------------


def job(**overrides) -> JobRequirementInput:
    values = {"id": "backend-1", "title": "Backend", "text": "", "required_skills": ("Python",)}
    return JobRequirementInput(**{**values, **overrides})


def test_wb_inp_12_blank_job_id_is_rejected():
    """WB-INP-12, P1: 1-2-X."""
    with pytest.raises(ValidationError):
        job(id="  ")


def test_wb_inp_13_no_required_skills_is_rejected():
    """WB-INP-13, P2: 1-3-4-X."""
    with pytest.raises(ValidationError) as error:
        job(required_skills=())
    assert field_of(error) == "required_skills"


def test_wb_inp_14_blank_skill_is_rejected():
    """WB-INP-14, P3: 1-3-5-6-X."""
    with pytest.raises(ValidationError) as error:
        job(required_skills=("Python", " "))
    assert "blank" in error.value.message


def test_wb_inp_15_valid_job_passes_every_check():
    """WB-INP-15, P4: 1-3-5-X."""
    assert job().required_skills == ("Python",)


def test_wb_inp_16_blank_title_alone_is_rejected():
    """WB-INP-16, N1 condition coverage: id valid, `not title.strip()` true."""
    with pytest.raises(ValidationError):
        job(title="")


def test_wb_inp_17_more_than_50_skills_is_rejected():
    """WB-INP-17, N3 condition coverage: `len(required_skills) > 50` true alone."""
    with pytest.raises(ValidationError) as error:
        job(required_skills=tuple(f"skill-{i}" for i in range(51)))
    assert field_of(error) == "required_skills"


def test_wb_inp_18_empty_string_skill_is_rejected():
    """WB-INP-18, N5 generator condition `not s` (empty string) rather than `not s.strip()`."""
    with pytest.raises(ValidationError):
        job(required_skills=("",))


# --- _check_number (RunConfig, FR-05, FR-09) ----------------------------------------------------------------------


def test_wb_inp_19_nan_is_rejected_as_not_finite():
    """WB-INP-19, P1: 1-2-X. NaN would make every later comparison false (BB-DEF-02)."""
    with pytest.raises(ValidationError) as error:
        _check_number("x", math.nan, 0.0, 1.0)
    assert "finite" in error.value.message


def test_wb_inp_20_out_of_range_value_is_rejected():
    """WB-INP-20, P2: 1-3-4-X."""
    with pytest.raises(ValidationError) as error:
        _check_number("x", -0.5, 0.0, 1.0)
    assert "[0.0, 1.0]" in error.value.message


def test_wb_inp_21_value_in_range_passes():
    """WB-INP-21, P3: 1-3-X."""
    assert _check_number("x", 0.5, 0.0, 1.0) is None


@pytest.mark.parametrize(
    "value",
    [True, "0.5", math.inf],
    ids=["WB-INP-22 bool", "WB-INP-23 not a number", "WB-INP-24 infinity"],
)
def test_wb_inp_22_24_other_conditions_of_the_finite_predicate(value):
    """WB-INP-22..24, N1 condition coverage: each of the three disjuncts true alone."""
    with pytest.raises(ValidationError) as error:
        _check_number("x", value, 0.0, 1.0)
    assert "finite" in error.value.message


def test_wb_inp_25_value_above_the_upper_bound_is_rejected():
    """WB-INP-25, N3 condition coverage: the `value <= high` half of the chained comparison false."""
    with pytest.raises(ValidationError):
        _check_number("x", 1.5, 0.0, 1.0)


def test_wb_inp_run_config_rejects_a_zero_link_threshold():
    """VV-AN-04 decision (M3): RunConfig excludes 0, so no account is linked without a matching signal."""
    with pytest.raises(ValidationError) as error:
        RunConfig(link_threshold=0.0)
    assert field_of(error) == "link_threshold"


# --- RatingClaimRule.verify (FR-12) -------------------------------------------------------------------------------

RATING = RatingClaimRule()


def achievement(node_id, platform="codeforces", rating=None, max_rating=None, rank=None, kind="achievement"):
    value = {"platform": platform, "rating": rating, "max_rating": max_rating, "rank": rank}
    return EvidenceNode(node_id, "run-1", "cand-1", "snap-1", platform, "octo", kind, value, "$")


def rating_claim(rating=1600, platform="codeforces"):
    return Claim("claim-1", "cand-1", f"{platform} rating {rating}", "rating", platform, rating=rating)


def test_wb_sco_12_no_evidence_is_unsupported():
    """WB-SCO-12, P1: 1-2-5-6-X. The loop body is never entered."""
    verdict = RATING.verify(rating_claim(), [], "run-1")
    assert verdict.label == "unsupported" and verdict.evidence_node_ids == ()


def test_wb_sco_13_node_that_is_not_an_achievement_is_skipped():
    """WB-SCO-13, P2: 1-2-3-2-5-6-X."""
    verdict = RATING.verify(rating_claim(), [achievement("n1", rating=1700, kind="skill")], "run-1")
    assert verdict.label == "unsupported"


def test_wb_sco_14_matching_rating_supports_the_claim():
    """WB-SCO-14, P3: 1-2-3-4-2-5-7-X."""
    verdict = RATING.verify(rating_claim(1600), [achievement("n1", rating=1650)], "run-1")
    assert verdict.label == "supported" and verdict.evidence_node_ids == ("n1",)


def test_wb_sco_15_achievement_without_any_rating_is_unsupported():
    """WB-SCO-15, P4: 1-2-3-4-2-5-6-X. N4 runs, but `found` is empty, so nothing is used."""
    verdict = RATING.verify(rating_claim(), [achievement("n1")], "run-1")
    assert verdict.label == "unsupported" and verdict.evidence_node_ids == ()


def test_wb_sco_16_achievement_on_another_platform_is_skipped():
    """WB-SCO-16, N3 condition coverage: kind matches, platform does not."""
    verdict = RATING.verify(rating_claim(platform="codeforces"), [achievement("n1", "leetcode", 2000)], "run-1")
    assert verdict.label == "unsupported"


def test_wb_sco_17_claim_without_a_rating_value_is_unsupported():
    """WB-SCO-17, N5 condition coverage: ratings found, `not claim.rating` true."""
    verdict = RATING.verify(rating_claim(rating=None), [achievement("n1", rating=1700)], "run-1")
    assert verdict.label == "unsupported"


def test_wb_sco_18_best_of_rating_and_max_rating_with_rank_in_the_rationale():
    """WB-SCO-18, N4/N7 conditional expressions: max_rating counts, and a rank is named when present."""
    verdict = RATING.verify(
        rating_claim(1600), [achievement("n1", rating=1400, max_rating=1610, rank="expert")], "run-1"
    )
    assert verdict.label == "supported"
    assert "1610" in verdict.rationale and "rank expert" in verdict.rationale


@pytest.mark.parametrize(
    ("best", "label"),
    [(1280, "partially_supported"), (1279, "unsupported")],
    ids=["WB-SCO-19a partial at 80%", "WB-SCO-19b unsupported below 80%"],
)
def test_wb_sco_19_threshold_label_below_the_claim(best, label):
    """WB-SCO-19, N7 callee `_threshold_label`: both outcomes below the claimed rating."""
    assert RATING.verify(rating_claim(1600), [achievement("n1", rating=best)], "run-1").label == label


# --- PipelineRun.resume (QR-05) -----------------------------------------------------------------------------------


class _BrokenLLM(RuleBasedClaimProvider):
    def complete(self, prompt, schema):
        return {"unexpected": "shape"}


def _pipeline(repos, blobs, llm=None) -> PipelineRun:
    return PipelineRun(
        repos,
        blobs,
        FakeHttpClient(fixture_routes()),
        llm or RuleBasedClaimProvider(),
        in_memory_eraser(repos, blobs),
        HashingEmbedder(),
        RunConfig(min_interval_seconds=0.0),
    )


@pytest.fixture
def stores():
    return in_memory_repositories(), InMemoryBlobStore()


async def _collected_but_failed_run(stores, candidate_input, job_input) -> str:
    """A run that froze its snapshots and then failed in claim extraction: status 'failed', resumable."""
    with pytest.raises(ScoringError):
        await _pipeline(*stores, llm=_BrokenLLM()).execute(candidate_input, job_input, run_id="run-1")
    return "run-1"


async def test_wb_rec_01_unknown_run_is_not_found(stores):
    """WB-REC-01, P1: 1-2-3-X."""
    with pytest.raises(ValidationError) as error:
        await _pipeline(*stores).resume("no-such-run")
    assert error.value.code == "RUN_NOT_FOUND"


async def test_wb_rec_02_run_active_in_this_process_is_refused(stores):
    """WB-REC-02, P2: 1-2-4-5-X."""
    repos, _ = stores
    repos.runs.add(RunRecord("run-1", "cand-1", "job-1", "running", NOW, collected_at=NOW))
    pipeline = _pipeline(*stores)
    pipeline._active.add("run-1")  # pylint: disable=protected-access  # white-box: the in-process guard
    with pytest.raises(ValidationError) as error:
        await pipeline.resume("run-1")
    assert error.value.code == "RUN_IN_PROGRESS"


async def test_wb_rec_03_finished_run_is_not_resumable(stores):
    """WB-REC-03, P3: 1-2-4-6-7-X (status 'done')."""
    repos, _ = stores
    repos.runs.add(RunRecord("run-1", "cand-1", "job-1", "done", NOW, NOW, collected_at=NOW))
    with pytest.raises(ValidationError) as error:
        await _pipeline(*stores).resume("run-1")
    assert error.value.code == "RUN_NOT_RESUMABLE"


async def test_wb_rec_04_analysis_failing_again_marks_the_run_failed(stores):
    """WB-REC-04, P4: 1-2-4-6-8-9-X. The run stays resumable for a later attempt."""
    run_id = await _collected_but_failed_run(stores, candidate(), job())
    with pytest.raises(ScoringError):
        await _pipeline(*stores, llm=_BrokenLLM()).resume(run_id)
    run = stores[0].runs.get(run_id)
    assert run.status == "failed" and run.collected_at is not None


async def test_wb_rec_05_failed_run_resumes_to_done(stores):
    """WB-REC-05, P5: 1-2-4-6-8-10-X, from a run that failed after collection (e.g. an LLM outage)."""
    run_id = await _collected_but_failed_run(stores, candidate(), job())
    report = await _pipeline(*stores).resume(run_id)
    assert stores[0].runs.get(run_id).status == "done"
    assert stores[0].score_reports.get(run_id) == report


async def test_wb_rec_06_running_run_without_frozen_snapshots_is_not_resumable(stores):
    """WB-REC-06, N6 condition coverage: status allows it, `collected_at is None` alone makes it false."""
    repos, _ = stores
    repos.runs.add(RunRecord("run-1", "cand-1", "job-1", "running", NOW))
    with pytest.raises(ValidationError) as error:
        await _pipeline(*stores).resume("run-1")
    assert error.value.code == "RUN_NOT_RESUMABLE"


async def test_wb_rec_07_stopped_resume_releases_the_run_and_keeps_it_resumable(stores):
    """WB-REC-07, N8 -> finally -> X: CancelledError is not an Exception, so N9 is skipped but the guard is released."""
    run_id = await _collected_but_failed_run(stores, candidate(), job())
    pipeline = _pipeline(*stores)

    async def stopped(*_args, **_kwargs):
        raise asyncio.CancelledError

    pipeline._extractor.extract_run = stopped  # pylint: disable=protected-access
    with pytest.raises(asyncio.CancelledError):
        await pipeline.resume(run_id)
    assert pipeline._active == set()  # pylint: disable=protected-access
    assert stores[0].runs.get(run_id).status == "failed"
    await _pipeline(*stores).resume(run_id)
    assert stores[0].runs.get(run_id).status == "done"


def test_wb_rec_cancellation_is_not_recorded_as_a_failure(stores):
    """A stopped process (CancelledError) leaves the run 'running' and resumable, unlike an exception (INS-04)."""
    pipeline = _pipeline(*stores)

    async def stopped(*_args, **_kwargs):
        raise asyncio.CancelledError

    pipeline._extractor.extract_run = stopped  # pylint: disable=protected-access
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(pipeline.execute(candidate(), job(), run_id="run-1"))
    assert stores[0].runs.get("run-1").status == "running"
