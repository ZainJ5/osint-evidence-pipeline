"""PostgresRepository passes the same Repository contract as the in-memory fake (LSP), on temporary tables."""

import pytest
from psycopg import sql

from pipeline.adapters.postgres import PostgresRepository, Table
from tests.repository_contract import InsertOnlyRepositoryContract, Thing, UpsertRepositoryContract

pytestmark = pytest.mark.integration


def _empty_repository(database, name: str, upsert: bool) -> PostgresRepository:
    table = sql.Identifier(name)
    database.query(
        sql.SQL(
            "CREATE TEMP TABLE IF NOT EXISTS {} (id TEXT PRIMARY KEY, label TEXT NOT NULL, tag TEXT NOT NULL)"
        ).format(table)
    )
    database.query(sql.SQL("TRUNCATE {}").format(table))
    return PostgresRepository(database, Table(name, ("id", "label", "tag"), upsert=upsert), lambda row: Thing(**row))


class TestPostgresInsertOnlyRepository(InsertOnlyRepositoryContract):
    @pytest.fixture
    def repository(self, database):
        return _empty_repository(database, "contract_insert_only", upsert=False)


class TestPostgresUpsertRepository(UpsertRepositoryContract):
    @pytest.fixture
    def repository(self, database):
        return _empty_repository(database, "contract_upsert", upsert=True)
