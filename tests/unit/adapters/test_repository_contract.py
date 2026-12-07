"""Shared contract that every Repository implementation must satisfy (LSP).
Any class inheriting from pipeline.core.ports.Repository must pass every case
here. New implementations (e.g. Postgres) are added to the `repository`
fixture's params and must pass unchanged.
"""

from dataclasses import dataclass

import pytest

from pipeline.adapters.fakes import InMemoryRepository


@dataclass(frozen=True)
class _Thing:
    id: str
    label: str
    tag: str


def _make(id_: str, label: str = "x", tag: str = "a") -> _Thing:
    return _Thing(id=id_, label=label, tag=tag)


@pytest.fixture(params=["in_memory"])
def repository(request):
    if request.param == "in_memory":
        return InMemoryRepository()
    raise NotImplementedError(request.param)


class TestRepositoryContract:
    def test_get_returns_none_for_unknown_id(self, repository):
        assert repository.get("nope") is None

    def test_add_then_get_returns_the_item(self, repository):
        item = _make("1")
        repository.add(item)
        assert repository.get("1") == item

    def test_add_is_idempotent_for_same_item(self, repository):
        item = _make("1")
        repository.add(item)
        repository.add(item)
        assert repository.list_by() == [item]

    def test_list_by_with_no_filters_returns_all(self, repository):
        a, b = _make("1", tag="x"), _make("2", tag="y")
        repository.add(a)
        repository.add(b)
        assert set(repository.list_by()) == {a, b}

    def test_list_by_filters_by_attribute(self, repository):
        a, b = _make("1", tag="x"), _make("2", tag="y")
        repository.add(a)
        repository.add(b)
        assert repository.list_by(tag="x") == [a]
