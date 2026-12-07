"""The in-memory repository passes the shared Repository contract (LSP); PostgreSQL runs the same cases in
`tests/integration/test_repository_contract_postgres.py`."""

import dataclasses

import pytest

from pipeline.adapters.fakes import InMemoryRepository, in_memory_repositories
from pipeline.adapters.postgres import TABLES
from tests.repository_contract import InsertOnlyRepositoryContract, UpsertRepositoryContract


class TestInMemoryInsertOnlyRepository(InsertOnlyRepositoryContract):
    @pytest.fixture
    def repository(self):
        return InMemoryRepository()


class TestInMemoryUpsertRepository(UpsertRepositoryContract):
    @pytest.fixture
    def repository(self):
        return InMemoryRepository(upsert=True)


def test_in_memory_repositories_use_the_same_mode_as_their_postgres_table():
    repos = in_memory_repositories()
    for field in dataclasses.fields(repos):
        assert getattr(repos, field.name).upsert is TABLES[field.name].upsert, field.name
