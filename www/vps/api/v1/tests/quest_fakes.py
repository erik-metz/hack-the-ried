"""Scripted in-memory stand-ins for the psycopg pool used by quest tests."""

from contextlib import asynccontextmanager


class FakeCursor:
    def __init__(self, rows):
        self.rows = rows

    async def fetchone(self):
        return self.rows[0] if self.rows else None

    async def fetchall(self):
        return list(self.rows)


class FakeConnection:
    """Records every statement; ``handler(query, params)`` returns result rows."""

    def __init__(self, handler=None):
        self.handler = handler or (lambda query, params: [])
        self.calls = []

    async def execute(self, query, params=None):
        self.calls.append((query, params))
        return FakeCursor(self.handler(query, params) or [])

    @asynccontextmanager
    async def transaction(self):
        yield

    def queries(self, fragment):
        return [(query, params) for query, params in self.calls if fragment in query]


class FakePool:
    def __init__(self, connection):
        self.conn = connection

    @asynccontextmanager
    async def connection(self):
        yield self.conn
