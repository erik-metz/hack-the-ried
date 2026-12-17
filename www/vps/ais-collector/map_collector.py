"""Five-minute, normal headed Chromium acquisition for the authorized Rhine map."""
import argparse
import asyncio
import base64
import json
import logging
import os
import re
import time
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit

import psycopg
from collector import persist_sample
from map_protocol import (
    DETAIL_PATH,
    DISCOVERY_PATH,
    SOURCE,
    MarkerGone,
    ProtocolChanged,
    map_vessels,
    position,
)
from playwright.async_api import Error as BrowserError
from playwright.async_api import TimeoutError as BrowserTimeout
from playwright.async_api import async_playwright

MAP_PROVIDER = os.environ['RHINE_MAP_PROVIDER']
BASE = f'https://www.{MAP_PROVIDER}.com/'
LOG = logging.getLogger('rhein-map')
HEARTBEAT = Path('/tmp/rhein-map-heartbeat')
STATUS = Path('/tmp/rhein-map-status.json')
CYCLE_TIMEOUT = 240
PAGE_TIMEOUT = 45000
SHIP_PAUSE = 0.4  # Seconds between ship selections, roughly a person clicking through.
MAP_FRAME = re.compile(r'/api/pub/mp\d*')
FETCH = """async url => {
  const response = await fetch(url, {credentials: 'same-origin'});
  const bytes = new Uint8Array(await response.arrayBuffer());
  if (bytes.length > 2000000) return [response.status, null];
  let binary = '';
  for (let i = 0; i < bytes.length; i += 8192) binary += String.fromCharCode(...bytes.subarray(i, i + 8192));
  return [response.status, btoa(binary)];
}"""


class MissingVessel(Exception):
    """A marker may outlive its public ship detail."""


class SourceUnavailable(RuntimeError):
    """The provider did not answer as a working map would; the message says how."""


def describe(exc):
    """One short, operator-readable line for logs and collection_attempts."""
    if isinstance(exc, asyncio.TimeoutError | TimeoutError) and not isinstance(exc, BrowserError):
        return f'Cycle exceeded {CYCLE_TIMEOUT} s'
    lines = str(exc).strip().splitlines()
    detail = lines[0] if lines else ''
    return f'{type(exc).__name__}: {detail}'[:300] if detail else type(exc).__name__


def checked(status, body):
    if status in (404, 410):
        raise MissingVessel
    if status in (401, 403, 429):
        raise SourceUnavailable(f'HTTP {status} from provider API (access blocked or rate limited)')
    if status != 200:
        raise SourceUnavailable(f'HTTP {status} from provider API')
    if body is None:
        raise ValueError('Oversized response')
    return body


async def fetch(page, path):
    """Same-origin request from the loaded map, as a marker click issues it."""
    status, data = await page.evaluate(FETCH, path)
    return checked(status, None if data is None else base64.b64decode(data))


async def discover(page):
    """Load the map once and capture its own marker frame for the Rhine viewport."""
    try:
        async with page.expect_response(lambda r: MAP_FRAME.fullmatch(urlsplit(r.url).path),
                                        timeout=PAGE_TIMEOUT) as listing:
            document = await page.goto(BASE, wait_until='domcontentloaded', timeout=PAGE_TIMEOUT)
            if document is None or document.status != 200:
                raise SourceUnavailable(f'Map page HTTP {document.status if document else "none"}')
    except BrowserTimeout:
        title = ''
        try:
            title = await page.title()
        except BrowserError:
            pass
        if re.search(r'just a moment|attention required|captcha|access denied', title, re.IGNORECASE):
            raise SourceUnavailable(f'Bot protection page instead of map: {title[:80]}') from None
        raise SourceUnavailable(f'No map frame request within {PAGE_TIMEOUT//1000} s '
                                f'(page title {title[:80]!r}); map endpoint or page script changed') from None
    response = await listing.value
    url = urlsplit(response.url)
    if url.path != DISCOVERY_PATH:
        raise ProtocolChanged(f'Map frame moved to {url.path}; adapter supports {DISCOVERY_PATH}')
    query = dict(parse_qsl(url.query))
    try:
        zoom = int(query.get('zoom', ''))
    except ValueError:
        raise ProtocolChanged('Map frame request without zoom') from None
    body = checked(response.status, await response.body())
    return map_vessels(body, zoom), url.path, query, zoom


async def harvest(vessels, get, frame_path, query, zoom, conn=None, pause=SHIP_PAUSE):
    """Select each fresh marker like a click: detail JSON plus the selected map frame."""
    if len(vessels) > 80:
        raise ValueError('Unexpected vessel count')
    accepted = rejected = 0
    reason = ''
    for vessel in vessels:
        ident = vessel['id']
        if vessel['age_code'] > 10 or (vessel['age_code'] < 0 and vessel['age_code'] & 127):
            continue
        await asyncio.sleep(pause)
        try:
            detail_body = await get(DETAIL_PATH + ident)
            frame_body = await get(frame_path + '?' + urlencode(dict(query, mmsi=ident)))
            sample, marker = position(frame_body, detail_body, ident, zoom=zoom)
        except (MissingVessel, MarkerGone):
            LOG.info('Map marker %s has no current public detail', ident)
            continue
        except (ValueError, TypeError, KeyError, OverflowError) as exc:
            rejected += 1
            reason = describe(exc)
            LOG.warning('Rejected incompatible map observation: %s', reason)
            continue
        if sample:
            if conn:
                # Archive the paired provider data; no cookies or browser state.
                raw = json.dumps({'marker_hex': marker['raw'].hex(),
                                  'details': json.loads(detail_body)}, separators=(',', ':')).encode()
                await persist_sample(conn, sample, raw, SOURCE)
            accepted += 1
            LOG.info('Fresh map ship %s at %s', sample['mmsi'], sample['timestamp'].isoformat())
    if rejected and not accepted:
        # A cycle in which every ship is incompatible is a format change, not an empty river.
        raise ProtocolChanged(f'All {rejected} map observations rejected ({reason})')
    return len(vessels), accepted


async def acquire(conn=None):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        try:
            context = await browser.new_context(viewport={'width': 1280, 'height': 900},
                storage_state={'cookies': [], 'origins': [{'origin': BASE.rstrip('/'),
                    'localStorage': [{'name': f'{MAP_PROVIDER}-mapPosition', 'value': '10,8.425,49.645'}]}]})
            page = await context.new_page()
            vessels, frame_path, query, zoom = await discover(page)
            return await harvest(vessels, lambda path: fetch(page, path), frame_path, query, zoom, conn)
        finally:
            await browser.close()


def write_status(ok, **fields):
    try:
        previous = json.loads(STATUS.read_text())
    except (OSError, ValueError):
        previous = {}
    now = time.time()
    state = {'ok': ok, 'at': now, 'last_success': now if ok else previous.get('last_success'),
             'failing_since': None if ok else (previous.get('failing_since') or now), **fields}
    try:
        STATUS.write_text(json.dumps(state))
        if ok:
            HEARTBEAT.touch()
    except OSError:
        LOG.warning('Cannot write map status file')


async def run(once=False, probe=False):
    interval = max(300, int(os.getenv('RHINE_MAP_INTERVAL_SECONDS', '300')))
    db = {'host': os.getenv('DB_HOST', 'timescaledb'), 'port': int(os.getenv('DB_PORT', '5432')),
          'dbname': os.getenv('DB_NAME', 'mydatabase'), 'user': os.getenv('DB_USER', 'postgres'),
          'password': os.getenv('DB_PASSWORD', ''), 'connect_timeout': 10,
          'options': os.getenv('DB_OPTIONS', '')}
    while True:
        start = asyncio.get_running_loop().time()
        try:
            if probe:
                counts = await asyncio.wait_for(acquire(), timeout=CYCLE_TIMEOUT)
            else:
                async with await psycopg.AsyncConnection.connect(**db, autocommit=True) as conn:
                    ready = await (await conn.execute("SELECT to_regclass('ais_vessels'),to_regprocedure('write_movement_position(jsonb,boolean)')")).fetchone()
                    if not all(ready):
                        raise RuntimeError('Missing AIS schema')
                    counts = await asyncio.wait_for(acquire(conn), timeout=CYCLE_TIMEOUT)
                    await conn.execute("INSERT INTO collection_attempts(source_id,status) VALUES (%s,'success')", (SOURCE,))
                write_status(True, discovered=counts[0], fresh=counts[1])
            LOG.info('Rhine map cycle: discovered=%s fresh=%s', *counts)
        except (BrowserError, psycopg.Error, OSError, RuntimeError, ValueError, TimeoutError) as exc:
            message = describe(exc)
            LOG.warning('Rhine map acquisition failed: %s', message)
            if not probe:
                write_status(False, error=message)
                try:
                    async with await psycopg.AsyncConnection.connect(**db, autocommit=True) as conn:
                        await conn.execute("INSERT INTO collection_attempts(source_id,status,error) VALUES (%s,'failed',%s)", (SOURCE, message))
                except (psycopg.Error, OSError):
                    LOG.warning('Cannot record map failure')
            if once:
                raise
        if once:
            return
        await asyncio.sleep(max(0, interval-(asyncio.get_running_loop().time()-start)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--once', action='store_true')
    parser.add_argument('--probe', action='store_true', help='No database access or writes')
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    asyncio.run(run(args.once, args.probe))
