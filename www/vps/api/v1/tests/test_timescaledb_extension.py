"""An outdated TimescaleDB extension stops every background job.

After the image moved to PostgreSQL 16.16 the database still ran extension
2.30.2, and each job (core_storage_retention_job included) ended with
``cannot drop portal "" while it is being set up`` and rolled back.
"""

import os
import unittest
from unittest.mock import MagicMock

import psycopg
from timescaledb_extension import (
    UPDATE_SQL,
    extension_versions,
    update_extension,
    warn_if_outdated,
)


class FakeConnection:
    def __init__(self, server, number):
        self.server, self.number = server, number

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def execute(self, query):
        self.server.statements.append((self.number, query))
        if query == UPDATE_SQL:
            self.server.installed = self.server.default
            return self
        self.row = (self.server.installed, self.server.default)
        return self

    async def fetchone(self):
        return self.row


class FakeServer:
    def __init__(self, installed, default):
        self.installed, self.default = installed, default
        self.statements, self.sessions = [], 0

    async def connect(self, dsn, autocommit):
        assert autocommit
        self.sessions += 1
        return FakeConnection(self, self.sessions)


class UpdateTests(unittest.IsolatedAsyncioTestCase):
    async def test_outdated_extension_is_updated_as_first_statement_of_a_session(self):
        server = FakeServer("2.30.2", "2.32.3")
        self.assertEqual(await update_extension("", server.connect), ("2.30.2", "2.32.3"))
        updates = [n for n, query in server.statements if query == UPDATE_SQL]
        self.assertEqual(len(updates), 1)
        first = {}
        for number, query in server.statements:
            first.setdefault(number, query)
        self.assertEqual(first[updates[0]], UPDATE_SQL)

    async def test_current_extension_is_left_alone(self):
        server = FakeServer("2.32.3", "2.32.3")
        self.assertEqual(await update_extension("", server.connect), ("2.32.3", "2.32.3"))
        self.assertNotIn(UPDATE_SQL, [query for _, query in server.statements])

    async def test_missing_extension_is_not_created(self):
        server = FakeServer(None, "2.32.3")
        self.assertEqual(await update_extension("", server.connect), (None, None))
        self.assertNotIn(UPDATE_SQL, [query for _, query in server.statements])

    async def test_failed_update_is_reported(self):
        server = FakeServer("2.30.2", "2.32.3")

        async def stuck(dsn, autocommit):
            connection = await server.connect(dsn, autocommit)
            server.default = "2.32.3"
            if server.sessions == 3:
                server.installed = "2.30.2"
            return connection

        with self.assertRaisesRegex(RuntimeError, "2.30.2"):
            await update_extension("", stuck)

    async def test_startup_warns_about_an_outdated_extension(self):
        log = MagicMock()
        server = FakeServer("2.30.2", "2.32.3")
        self.assertTrue(await warn_if_outdated(await server.connect("", True), log))
        log.warning.assert_called_once()
        log = MagicMock()
        current = FakeServer("2.32.3", "2.32.3")
        self.assertFalse(await warn_if_outdated(await current.connect("", True), log))
        log.warning.assert_not_called()


@unittest.skipUnless(os.getenv("COLLECTOR_TEST_TIMESCALE") == "1"
                     and os.getenv("COLLECTOR_TEST_DATABASE_URL"),
                     "Set COLLECTOR_TEST_TIMESCALE=1 and a disposable TimescaleDB DSN")
class TimescaleTests(unittest.IsolatedAsyncioTestCase):
    async def test_update_is_idempotent_on_a_current_database(self):
        dsn = os.environ["COLLECTOR_TEST_DATABASE_URL"]
        async with await psycopg.AsyncConnection.connect(dsn, autocommit=True) as conn:
            await conn.execute("CREATE EXTENSION IF NOT EXISTS timescaledb")
            installed, default = await extension_versions(conn)
        self.assertEqual(await update_extension(dsn), (default, default))
        self.assertEqual(installed, default)


if __name__ == "__main__":
    unittest.main()
