"""Bring the TimescaleDB extension up to the library shipped in the image.

A new ``timescale/timescaledb`` image ships new extension libraries, but the
database keeps loading the installed extension version until
``ALTER EXTENSION timescaledb UPDATE`` runs. An old extension library on a
newer PostgreSQL minor release can break every background job: TimescaleDB
before 2.32.1 on PostgreSQL 16.16/17.12/18.7 fails each job with
``cannot drop portal "" while it is being set up`` (timescale/timescaledb#11038)
and rolls back the job's work, including ``core_storage_retention_job``.

The update must be the first statement of a fresh session, before that session
has loaded the old library, so it runs on its own new connection. Idempotent:
nothing happens when the installed version already is the image default.

Usage, inside the API container::

    python timescaledb_extension.py          # update when outdated
    python timescaledb_extension.py --check  # exit 1 when outdated
"""

import argparse
import asyncio
import os
import sys

import psycopg

VERSIONS_SQL = """SELECT installed_version, default_version
    FROM pg_available_extensions WHERE name='timescaledb'"""
UPDATE_SQL = "ALTER EXTENSION timescaledb UPDATE"


def conninfo():
    return psycopg.conninfo.make_conninfo(
        host=os.getenv("DB_HOST", "timescaledb"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "mydatabase"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        connect_timeout=10,
    )


async def extension_versions(conn):
    """Return (installed, default); installed is None when not installed."""
    row = await (await conn.execute(VERSIONS_SQL)).fetchone()
    if row is None:
        return None, None
    if isinstance(row, dict):
        return row["installed_version"], row["default_version"]
    return row[0], row[1]


async def warn_if_outdated(conn, log):
    """Log, never fail: an outdated extension stops all background jobs."""
    try:
        installed, default = await extension_versions(conn)
    except psycopg.Error as error:
        log.warning("Could not read the timescaledb extension version: %s", error)
        return False
    if installed is not None and installed != default:
        log.warning(
            "timescaledb extension %s is older than the image library %s; "
            "background jobs may fail. Run: python timescaledb_extension.py",
            installed, default)
        return True
    return False


async def update_extension(dsn, connect=psycopg.AsyncConnection.connect):
    """Update when outdated; return (before, after) installed versions."""
    async with await connect(dsn, autocommit=True) as conn:
        before, default = await extension_versions(conn)
    if before is None or before == default:
        return before, before
    # Fresh session: the update must precede anything that loads the library.
    async with await connect(dsn, autocommit=True) as conn:
        await conn.execute(UPDATE_SQL)
    async with await connect(dsn, autocommit=True) as conn:
        after, default = await extension_versions(conn)
    if after != default:
        raise RuntimeError(f"timescaledb is at {after}, expected {default}")
    return before, after


async def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="only report; exit 1 when the extension is outdated")
    args = parser.parse_args(argv)
    dsn = conninfo()
    if args.check:
        async with await psycopg.AsyncConnection.connect(dsn, autocommit=True) as conn:
            installed, default = await extension_versions(conn)
        print(f"timescaledb installed={installed} available={default}")
        return 0 if installed == default else 1
    before, after = await update_extension(dsn)
    print(f"timescaledb {before} -> {after}" if before != after
          else f"timescaledb already at {after}")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
