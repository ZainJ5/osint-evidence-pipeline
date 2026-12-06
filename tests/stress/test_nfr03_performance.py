"""NFR-03 / QR-07: collection of a 50-repository candidate and top-k search over 10,000 vectors."""

import asyncio
import random
import statistics
import time

import pytest

from pipeline.adapters.fakes import FakeHttpClient, json_response
from pipeline.core.collection import CollectionRunner, CollectorFactory, RateLimiter
from pipeline.core.inputs import RunConfig
from pipeline.core.matching.vector_index import InMemoryVectorIndex
from pipeline.core.ports import HttpClient, HttpResponse

REPOS = 50
LATENCY = 1.0  # seconds per call; pessimistic for the GitHub, Codeforces and LeetCode APIs
COLLECTION_BUDGET = 300.0
VECTORS, DIM, K = 10_000, 384, 10
SEARCH_BUDGET_MS = 300.0
SEARCH_RUNS = 20


class VirtualClock:
    """Time that only moves when someone sleeps. Concurrent sleeps add up, so the total is an upper bound."""

    def __init__(self):
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    async def sleep(self, delay: float) -> None:
        self.now += max(delay, 0.0)
        await asyncio.sleep(0)


class SlowHttp(HttpClient):
    """Adds LATENCY of virtual time to every call."""

    def __init__(self, inner: HttpClient, clock: VirtualClock):
        self._inner, self._clock = inner, clock

    async def get(self, url: str, params: dict | None = None) -> HttpResponse:
        await self._clock.sleep(LATENCY)
        return await self._inner.get(url, params)

    async def post(self, url: str, json: dict) -> HttpResponse:
        await self._clock.sleep(LATENCY)
        return await self._inner.post(url, json)


def candidate_routes(handle: str) -> dict:
    gh, cf, lc = f"https://api.github.com/users/{handle}", "https://codeforces.com/api", "https://leetcode.com/graphql"
    ok = {"status": "OK", "result": []}
    routes = {
        gh: json_response(gh, {"login": handle}),
        f"{gh}/repos": json_response(gh, [{"name": f"repo{i}", "fork": False} for i in range(REPOS)]),
        f"{cf}/user.info": json_response(cf, ok),
        f"{cf}/user.rating": json_response(cf, ok),
        f"{cf}/user.status": json_response(cf, ok),
        lc: json_response(lc, {"data": {"matchedUser": {"username": handle}}}),
    }
    for i in range(REPOS):
        repo = f"https://api.github.com/repos/{handle}/repo{i}"
        routes[f"{repo}/languages"] = json_response(repo, {"Python": 100})
        routes[f"{repo}/commits"] = json_response(repo, [{"sha": "a"}])
    return routes


@pytest.mark.stress
async def test_fifty_repository_candidate_is_collected_within_five_minutes():
    clock, config = VirtualClock(), RunConfig()
    sources = {"github": "dev", "codeforces": "dev", "leetcode": "dev"}
    limiters = {
        source: RateLimiter(limiter.max_concurrent, limiter.min_interval, clock=clock, sleep=clock.sleep)
        for source in sources
        for limiter in [CollectorFactory.create_limiter(source, config)]
    }
    http = SlowHttp(FakeHttpClient(candidate_routes("dev")), clock)
    runner = CollectionRunner(CollectorFactory, http, config, limiters=limiters, sleep=clock.sleep)

    result = await runner.run(sources)

    assert result.failures == ()
    assert len(result.fetches) == 2 + 2 * REPOS + 3 + 1
    print(f"{len(result.fetches)} fetches at {LATENCY:.0f} s each: {clock.now:.1f} s of virtual time")
    assert clock.now < COLLECTION_BUDGET


@pytest.mark.stress
def test_top_k_search_over_ten_thousand_vectors_is_under_300_ms():
    rng = random.Random(7)
    index = InMemoryVectorIndex()
    for i in range(VECTORS):
        index.upsert(f"node-{i:05d}", [rng.uniform(-1.0, 1.0) for _ in range(DIM)])
    query = [rng.uniform(-1.0, 1.0) for _ in range(DIM)]

    timings = []
    for _ in range(SEARCH_RUNS):
        started = time.perf_counter()
        hits = index.search(query, K)
        timings.append((time.perf_counter() - started) * 1000)
    print(f"top-{K} over {VECTORS} vectors: median {statistics.median(timings):.1f} ms, max {max(timings):.1f} ms")

    assert len(hits) == K
    assert statistics.median(timings) < SEARCH_BUDGET_MS  # V&V plan pass criterion: median of 20 runs
    assert max(timings) < SEARCH_BUDGET_MS  # stricter: the first search also builds the matrix
