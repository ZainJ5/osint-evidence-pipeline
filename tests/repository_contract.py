"""Contract every Repository implementation must satisfy (LSP).

The in-memory fake and PostgreSQL run the same cases: `tests/unit/adapters/test_repository_contract.py` and
`tests/integration/test_repository_contract_postgres.py` subclass these classes and provide a `repository` fixture
that starts empty. Every table is insert-only except `runs`, whose status changes, so both modes are covered.
"""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Thing:
    id: str
    label: str = "x"
    tag: str = "a"


class RepositoryContract:
    """Cases that hold for every repository."""

    def test_get_returns_none_for_unknown_id(self, repository):
        assert repository.get("nope") is None

    def test_add_then_get_returns_the_item(self, repository):
        item = Thing("1")
        repository.add(item)
        assert repository.get("1") == item

    def test_add_is_idempotent_for_same_item(self, repository):
        item = Thing("1")
        repository.add(item)
        repository.add(item)
        assert repository.list_by() == [item]

    def test_list_by_with_no_filters_returns_all(self, repository):
        a, b = Thing("1", tag="x"), Thing("2", tag="y")
        repository.add(a)
        repository.add(b)
        assert set(repository.list_by()) == {a, b}

    def test_list_by_filters_by_attribute(self, repository):
        a, b = Thing("1", tag="x"), Thing("2", tag="y")
        repository.add(a)
        repository.add(b)
        assert repository.list_by(tag="x") == [a]

    def test_list_by_requires_every_filter_to_match(self, repository):
        a, b = Thing("1", label="p", tag="x"), Thing("2", label="q", tag="x")
        repository.add(a)
        repository.add(b)
        assert repository.list_by(tag="x", label="q") == [b]
        assert repository.list_by(tag="y") == []


class InsertOnlyRepositoryContract(RepositoryContract):
    """A stored item never changes: adding another item under its id is a no-op."""

    def test_a_different_item_under_an_existing_id_keeps_the_first(self, repository):
        first = Thing("1", label="first")
        repository.add(first)
        repository.add(replace(first, label="second"))
        assert repository.get("1") == first
        assert repository.list_by() == [first]


class UpsertRepositoryContract(RepositoryContract):
    """The latest item under an id replaces the stored one (run status changes)."""

    def test_a_different_item_under_an_existing_id_replaces_it(self, repository):
        first = Thing("1", label="running")
        repository.add(first)
        repository.add(replace(first, label="done"))
        assert repository.get("1") == replace(first, label="done")
        assert repository.list_by() == [replace(first, label="done")]
