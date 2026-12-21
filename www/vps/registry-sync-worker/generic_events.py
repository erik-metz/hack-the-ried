"""Manifest-driven public calendars that share one publication boundary.

Every adapter here publishes only occurrences whose venue resolves to one of
the four municipalities from explicit provider data (postcode, city or a
reviewed venue name in the manifest). Organizer or club addresses are never
used as a venue substitute.
"""

import asyncio
import hashlib
import json
import logging
import re
from datetime import UTC, datetime, timedelta
from html import unescape
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

from adapters import classify_category, sync_cultural_events_to_db_and_publish
from biblis_events import plain, window
from calendar_recurrence import expand_calendar
from club_events import event
from icalendar import Calendar
from municipal_events import (
    BERLIN,
    PLACES,
    POSTCODES,
    event_period,
    municipality_for_venue,
)
from publications import acquire

LOG = logging.getLogger(__name__)
MAX_PAGES = 40
MAX_ITEMS = 2000
DATE_TIME = re.compile(
    r"(\d{1,2})\.(\d{1,2})\.(\d{4})\s*(?:,|um)?\s*(\d{1,2})[.:](\d{2})\s*Uhr"
)


def current_time():
    return datetime.now(UTC)


class Fetcher:
    """Archive every provider response and remember its receipt."""

    def __init__(self, conn, client, source):
        self.conn, self.client, self.source = conn, client, source
        self.receipts, self.digests = [], []

    async def __call__(self, url=None, **kwargs):
        spacing = self.source.get("request_spacing_seconds", 0)
        if spacing and self.receipts:
            await asyncio.sleep(spacing)
        response, digest, attempt = await acquire(
            self.conn, self.client, self.source, url, **kwargs
        )
        self.receipts.append(attempt)
        self.digests.append(digest)
        return response


async def publish_source_events(conn, source, events, fetcher, now):
    """Replace this source's upcoming rows and keep archived past ones."""
    ids = [item["id"] for item in events]
    if len(ids) != len(set(ids)):
        raise ValueError("Calendar occurrence repeated")
    if len(ids) > MAX_ITEMS:
        raise ValueError("Calendar occurrences unbounded")
    today = now.astimezone(BERLIN).replace(hour=0, minute=0, second=0, microsecond=0)
    _, until = window(now)
    bundle = json.dumps(
        {"source_id": source["id"], "payload_sha256": fetcher.digests},
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    digest = hashlib.sha256(bundle).hexdigest()
    async with conn.transaction():
        await conn.execute(
            """DELETE FROM cultural_events WHERE source=%s
            AND NOT (id = ANY(%s)) AND COALESCE(end_time,start_time) >= %s
            AND start_time < %s""",
            (source["id"], ids, today, until),
        )
        await conn.execute(
            """INSERT INTO collected_payloads(sha256,size_bytes,content_type)
            VALUES (%s,%s,'application/json') ON CONFLICT DO NOTHING""",
            (digest, len(bundle)),
        )
        await sync_cultural_events_to_db_and_publish(conn, source, events, digest, now)
        for attempt in fetcher.receipts:
            await conn.execute(
                "UPDATE collection_attempts SET status='success' WHERE id=%s", (attempt,)
            )
    await conn.commit()
    LOG.info("Calendar %s: %s accepted occurrences", source["id"], len(events))


def same_site(url, source):
    parts = urlsplit(url or "")
    return parts.scheme in {"http", "https"} and parts.netloc == urlsplit(source["url"]).netloc


def local(value):
    if value.tzinfo is None:
        return value.replace(tzinfo=BERLIN)
    return value.astimezone(BERLIN)


# --- iCalendar feeds (WordPress plugins, public Google calendars) ------------


def calendar_series(calendar):
    """Split a calendar by UID so one unsupported series cannot hide the rest."""
    groups = {}
    for record in calendar.walk("VEVENT"):
        groups.setdefault(str(record.get("UID", "")), []).append(record)
    for uid, records in groups.items():
        part = Calendar()
        for record in records:
            part.add_component(record)
        try:
            yield from expand_calendar(part)
        except (ValueError, TypeError, KeyError) as exc:
            LOG.info("Calendar series deferred (%s): uid=%s", type(exc).__name__, uid[:40])


def ical_feed_events(body, source, now):
    calendar = Calendar.from_ical(body)
    if calendar.name != "VCALENDAR":
        raise ValueError("Calendar feed invalid")
    result, seen = [], set()
    for record, uid in calendar_series(calendar):
        if str(record.get("CLASS", "PUBLIC")).upper() not in {"PUBLIC", ""}:
            continue
        start = record.decoded("DTSTART")
        end = record.decoded("DTEND") if "DTEND" in record else None
        if isinstance(start, datetime):
            start = local(start)
            end = local(end) if isinstance(end, datetime) else start
        else:
            if end is not None and (isinstance(end, datetime) or end <= start):
                raise ValueError("Calendar all-day end invalid")
            last = (end - timedelta(days=1)) if end else start  # RFC 5545 exclusive end
            start, end = event_period(start.isoformat(), end_date=last.isoformat())
        title = plain(str(record.get("SUMMARY", ""))).strip()
        venue = plain(str(record.get("LOCATION", ""))).strip()
        exclude = source.get("exclude_titles")
        if exclude and re.search(exclude, title, re.IGNORECASE):
            continue
        link = str(record.get("URL", "")) or None
        identity = hashlib.sha256(f"{uid}\n{start.isoformat()}".encode()).hexdigest()[:24]
        if identity in seen:
            continue
        seen.add(identity)
        parsed = event(
            source,
            now,
            title,
            venue,
            start,
            end,
            description=plain(str(record.get("DESCRIPTION", "")))[:2000],
            url=link if same_site(link, source) else source.get("page_url", source["url"]),
            identity=identity,
        )
        if parsed:
            if str(record.get("STATUS", "")).upper() == "CANCELLED":
                parsed["status"] = "cancelled"
            result.append(parsed)
    return result


async def import_ical_feed(conn, client, source):
    now = current_time()
    fetch = Fetcher(conn, client, source)
    response = await fetch()
    events = ical_feed_events(response.content, source, now)
    await publish_source_events(conn, source, events, fetch, now)


# --- termine.ekhn.de (Evangelische Termine export) ----------------------------


def ekhn_termine_events(items, source, now):
    if not isinstance(items, list):
        raise TypeError("EKHN export is not a list")
    result = []
    first, until = window(now)
    for wrapper in items:
        item = wrapper.get("Veranstaltung") if isinstance(wrapper, dict) else None
        if not isinstance(item, dict) or not str(item.get("ID", "")).isdigit():
            raise ValueError("EKHN event identity missing")
        city, postcode = item.get("_place_CITY") or None, item.get("_place_ZIP") or None
        municipality = municipality_for_venue(
            item.get("_place_NAME", ""), city=city, postcode=postcode
        )
        if postcode and municipality and POSTCODES.get(postcode) != municipality:
            municipality = None
        if not municipality:
            continue
        if item.get("allDay"):
            last = (item.get("END") or "")[:10]
            if not last or last.startswith("0000"):
                last = item["START"][:10]
            start, end = event_period(item["START"][:10], end_date=last)
        else:
            start = datetime.fromisoformat(item["START_RFC"]).astimezone(BERLIN)
            end = datetime.fromisoformat(item.get("END_RFC") or item["START_RFC"]).astimezone(BERLIN)
        if end < start:
            raise ValueError("EKHN event ends before it starts")
        if end < first or start >= until:
            continue
        title = plain(item.get("_event_TITLE", "")).strip()
        if not title:
            continue
        venue = plain(item.get("_place_NAME", "")).strip()
        street = plain(item.get("_place_STREET_NR", "")).strip() or None
        description = plain(item.get("_event_SHORT_DESCRIPTION", "") or item.get("_event_LONG_DESCRIPTION", ""))[:2000]
        url = f"https://termine.ekhn.de/d-{item['ID']}"
        result.append({
            "id": f"{source['id']}-{item['ID']}",
            "title": title,
            "organizer": plain(item.get("_user_REALNAME", "")) or source.get("organizer", ""),
            "venue_name": venue or street or municipality,
            "municipality": municipality,
            "start_time": start.isoformat(),
            "end_time": end.isoformat(),
            "category": classify_category(title, item.get("_event_EVENTTYPE", "")),
            "description": description + " Preis unbekannt; Teilnahmebedingungen siehe Veranstaltungsseite.",
            "event_url": url,
            "ticket_url": url,
            "image_url": None,
            "postal_code": postcode,
            "street_address": street,
            "is_free": False,
            "source": source["id"],
            "status": "past" if end < now else "scheduled",
        })
    return result


async def import_ekhn_termine(conn, client, source):
    now = current_time()
    fetch = Fetcher(conn, client, source)
    response = await fetch()
    events = ekhn_termine_events(response.json(), source, now)
    await publish_source_events(conn, source, events, fetch, now)


# --- OpenCms Mercury event lists (Bistum Mainz parishes) ---------------------

MERCURY_ITEM = re.compile(
    r'data-listgroup="event-(\d{1,2})-(\d{1,2})-(\d{4})">(.*?)(?=data-listgroup=|<li class="list-entry|</ul>)',
    re.DOTALL,
)
MAX_DETAILS = 150


def mercury_rows(html, page_url, source):
    """List entries with their exact instance start; venue may be absent."""
    rows = []
    for day, month, year, block in MERCURY_ITEM.findall(html):
        link = re.search(r'href="([^"]+instancedate=(\d{10,14}))"', block)
        title = re.search(r'<span class="headline">(?:<span class="time">([^<]*)</span>)?(.*?)</span>', block, re.DOTALL)
        if not link or not title:
            continue
        start = datetime.fromtimestamp(int(link.group(2)) / 1000, UTC).astimezone(BERLIN)
        if (start.day, start.month, start.year) != (int(day), int(month), int(year)):
            raise ValueError("Mercury instance date disagrees with its list group")
        clock = (title.group(1) or "").strip()
        if clock and clock != start.strftime("%H:%M"):
            raise ValueError("Mercury instance time disagrees with its label")
        end = start
        span = re.search(r'<div class="teaser-date">[^<]*?(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})</div>', block)
        if span:
            if (int(span.group(1)), int(span.group(2))) != (start.hour, start.minute):
                raise ValueError("Mercury instance time disagrees with its date line")
            end = start.replace(hour=int(span.group(3)), minute=int(span.group(4)))
            end = max(end, start)
        place = re.search(r'<div class="teaser-place">(.*?)</div>', block, re.DOTALL)
        url = urljoin(page_url, unescape(link.group(1)))
        if not same_site(url, source):
            raise ValueError("External Mercury event target")
        rows.append({
            "title": plain(title.group(2)).strip(),
            "start": start,
            "end": end,
            "venue": plain(place.group(1)).strip() if place else "",
            "url": url,
        })
    return rows


def jsonld_place(html):
    """Venue text with explicit postcode and city from a detail page's Event."""
    for block in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.DOTALL):
        try:
            data = json.loads(block)
        except ValueError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if not isinstance(item, dict) or item.get("@type") != "Event":
                continue
            places = item.get("location") or {}
            places = places if isinstance(places, list) else [places]
            place = next(
                (p for p in places if isinstance(p, dict) and p.get("@type") == "Place"),
                {},
            )
            address = place.get("address")
            if not isinstance(address, dict):
                return ""
            name = plain(str(place.get("name", ""))).strip()
            street = plain(str(address.get("streetAddress", ""))).strip()
            postcode = str(address.get("postalCode", "")).strip()
            city = plain(str(address.get("addressLocality", ""))).strip()
            if not (postcode and city):
                return ""
            return ", ".join(filter(None, [name, street, f"{postcode} {city}"]))
    return ""


def mercury_event(row, source, now):
    parsed = event(
        source,
        now,
        row["title"],
        row["venue"],
        row["start"],
        row["end"],
        description="Termin laut Gottesdienst- und Veranstaltungsliste der Pfarrei.",
        url=row["url"],
        identity=hashlib.sha256(row["url"].encode()).hexdigest()[:24],
    )
    if parsed and row["end"] == row["start"]:
        parsed["end_time"] = None
    return parsed


def mercury_events(html, page_url, source, now):
    return [e for e in (mercury_event(r, source, now) for r in mercury_rows(html, page_url, source)) if e]


async def import_mercury_events(conn, client, source):
    now = current_time()
    fetch = Fetcher(conn, client, source)
    rows, seen_pages = {}, set()
    _, until = window(now)
    for page in range(1, source.get("max_pages", MAX_PAGES) + 1):
        url = source["url"] + ("&" if "?" in source["url"] else "?") + f"page={page}"
        response = await fetch(url)
        page_rows = mercury_rows(response.text, url, source)
        keys = frozenset(row["url"] for row in page_rows)
        if not keys or keys in seen_pages or keys <= set(rows):
            break
        seen_pages.add(keys)
        rows.update((row["url"], row) for row in page_rows if row["start"] < until)
    if source.get("venue_from_detail"):
        # Recurring entries share one detail document; fetch it once per series.
        series = {}
        for row in sorted(rows.values(), key=lambda row: row["start"]):
            if not row["venue"]:
                series.setdefault(urlsplit(row["url"]).path, []).append(row)
        for path, members in list(series.items())[:MAX_DETAILS]:
            venue = jsonld_place((await fetch(members[0]["url"])).text)
            for row in members:
                row["venue"] = venue
    events = [e for e in (mercury_event(row, source, now) for row in rows.values()) if e]
    await publish_source_events(conn, source, events, fetch, now)


# --- EKD/EKHN Typo3 content elements with explicit dates ---------------------

EKD_SECTION = re.compile(
    r'<section class="ekd-element element-text[^"]*"[^>]*>(.*?)</section>', re.DOTALL
)


def ekd_text_events(html, page_url, source, now):
    result = []
    for block in EKD_SECTION.findall(html):
        heading = re.search(r"<h[2-6][^>]*>(.*?)</h[2-6]>", block, re.DOTALL)
        paragraphs = [
            [plain(part).strip() for part in re.split(r"<br\s*/?>", p, flags=re.IGNORECASE)]
            for p in re.findall(r"<p[^>]*>(.*?)</p>", block, re.DOTALL)
        ]
        lines = [line for p in paragraphs for line in p if line]
        dated = [(i, DATE_TIME.search(line)) for i, line in enumerate(lines)]
        dated = [(i, m) for i, m in dated if m]
        if len(dated) != 1:
            continue  # undated, placeholder times ("XX.00") or several dates
        index, match = dated[0]
        day, month, year, hour, minute = map(int, match.groups())
        start = datetime(year, month, day, hour, minute, tzinfo=BERLIN)
        # The venue is the explicit "<Ort>, <Straße>" line after the date.
        venue = next(
            (line for line in lines[index + 1:] if re.match(r"^[\wÄÖÜäöüß. -]+,\s*\S", line)),
            "",
        )
        if not municipality_for_venue(venue.split(",", 1)[0]):
            continue
        # A specific line between date and venue ("Gottesdienst 2. Advent")
        # names the occurrence; otherwise the element heading does.
        between = lines[index + 1:lines.index(venue)] if venue in lines[index + 1:] else []
        title = between[0] if between else (plain(heading.group(1)).strip() if heading else "")
        parsed = event(
            source,
            now,
            title,
            venue,
            start,
            start,
            description=" ".join(lines)[:1500],
            url=page_url,
            identity=hashlib.sha256(f"{title}\n{start.isoformat()}\n{venue}".encode()).hexdigest()[:24],
        )
        if parsed:
            parsed["venue_name"] = venue
            parsed["street_address"] = venue.split(",", 1)[1].strip()
            parsed["end_time"] = None
            result.append(parsed)
    return result


async def import_ekd_text_events(conn, client, source):
    now = current_time()
    fetch = Fetcher(conn, client, source)
    events = []
    for url in [source["url"], *source.get("extra_urls", [])]:
        response = await fetch(url)
        events.extend(ekd_text_events(response.text, url, source, now))
    unique = {item["id"]: item for item in events}
    await publish_source_events(conn, source, list(unique.values()), fetch, now)


# --- DRK blood donation appointments ----------------------------------------

BLOOD_TITLE = re.compile(
    r"^(\d{5})\s+(.+?)\s+am\s+(\d{1,2})\.(\d{1,2})\.(\d{4}),\s*(\d{1,2}):(\d{2})\s*Uhr\s+bis\s+(\d{1,2}):(\d{2})\s*Uhr$"
)


def blood_donation_events(body, source, now):
    root = ElementTree.fromstring(body)
    if root.tag != "rss":
        raise ValueError("Blood donation feed invalid")
    result = []
    first, until = window(now)
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        match = BLOOD_TITLE.match(title)
        if not match:
            raise ValueError("Blood donation title format changed")
        postcode, city, day, month, year, h1, m1, h2, m2 = match.groups()
        municipality = municipality_for_venue("", city=city, postcode=postcode)
        if not municipality or POSTCODES.get(postcode) != municipality:
            continue
        start = datetime(int(year), int(month), int(day), int(h1), int(m1), tzinfo=BERLIN)
        end = datetime(int(year), int(month), int(day), int(h2), int(m2), tzinfo=BERLIN)
        if end <= start or end < first or start >= until:
            continue
        parts = [p.strip() for p in (item.findtext("description") or "").split(" - ") if p.strip(" -")]
        street = parts[0].lstrip("- ").strip() if parts else None
        venue = parts[-1].strip() if len(parts) > 1 else city
        link = (item.findtext("link") or "").strip()
        if urlsplit(link).netloc not in {"www.blutspende.de", "blutspende.de"}:
            raise ValueError("Unexpected blood donation link")
        key = link.rstrip("/").rsplit("/", 1)[-1]
        if not key.isdigit():
            raise ValueError("Blood donation identity missing")
        result.append({
            "id": f"{source['id']}-{key}",
            "title": "DRK-Blutspende",
            "organizer": "DRK-Blutspendedienst",
            "venue_name": f"{venue}, {city}",
            "municipality": municipality,
            "start_time": start.isoformat(),
            "end_time": end.isoformat(),
            "category": "civic",
            "description": "Blutspendetermin; Teilnahme nur mit Terminreservierung beim DRK-Blutspendedienst.",
            "event_url": link,
            "ticket_url": link,
            "image_url": None,
            "postal_code": postcode,
            "street_address": street,
            "is_free": True,
            "source": source["id"],
            "status": "past" if end < now else "scheduled",
        })
    return result


async def import_blood_donation(conn, client, source):
    now = current_time()
    fetch = Fetcher(conn, client, source)
    events = {}
    for postcode in source["postcodes"]:
        if postcode not in POSTCODES:
            raise ValueError("Blood donation postcode outside the region")
        response = await fetch(f"{source['url']}?radius=0&term={postcode}")
        for item in blood_donation_events(response.content, source, now):
            events[item["id"]] = item
    await publish_source_events(conn, source, list(events.values()), fetch, now)


# --- Public council meetings -------------------------------------------------

NON_PUBLIC_BODIES = re.compile(r"^\s*(?:Magistrat|Gemeindevorstand)\b", re.IGNORECASE)


def meeting(source, now, key, title, start, end, venue, municipality, postcode, street, url):
    first, until = window(now)
    if end < first or start >= until:
        return None
    return {
        "id": f"{source['id']}-{hashlib.sha256(key.encode()).hexdigest()[:20]}",
        "title": title,
        "organizer": source["organizer"],
        "venue_name": venue,
        "municipality": municipality,
        "start_time": start.isoformat(),
        "end_time": end.isoformat() if end != start else None,
        "category": "civic",
        "description": "Öffentliche Sitzung laut Ratsinformationssystem; Tagesordnung siehe Sitzungsseite.",
        "event_url": url,
        "ticket_url": url,
        "image_url": None,
        "postal_code": postcode,
        "street_address": street,
        "is_free": True,
        "source": source["id"],
        "status": "past" if end < now else "scheduled",
    }


def oparl_meetings(body, source, now):
    if not isinstance(body, dict) or not isinstance(body.get("data"), list):
        raise TypeError("OParl meeting list missing")
    result = []
    for item in body["data"]:
        if not isinstance(item, dict) or not item.get("id") or not item.get("start"):
            continue
        title = plain(item.get("name", "")).strip()
        if not title or NON_PUBLIC_BODIES.match(title) or item.get("deleted"):
            continue
        loc = item.get("location") or {}
        postcode, city = loc.get("postalCode"), loc.get("locality")
        municipality = municipality_for_venue("", city=city, postcode=postcode) if (postcode or city) else None
        if not municipality:
            continue
        start = datetime.fromisoformat(item["start"]).astimezone(BERLIN)
        end = datetime.fromisoformat(item.get("end") or item["start"]).astimezone(BERLIN)
        end = max(end, start)
        parsed = meeting(
            source, now, item["id"], title, start, end,
            plain(loc.get("room") or loc.get("description") or city), municipality,
            postcode, loc.get("streetAddress"), item.get("web") or source.get("page_url", source["url"]),
        )
        if parsed:
            if item.get("cancelled"):
                parsed["status"] = "cancelled"
            result.append(parsed)
    return result


RIM_ROW = re.compile(
    r'<td class="column-termin"><a[^>]*href="([^"]+)"[^>]*>[^<]*?(\d{2})\.(\d{2})\.(\d{4})\s+(\d{1,2}):(\d{2})\s*Uhr</a></td>\s*'
    r'<td class="column-uebersicht">(.*?)</td>\s*<td class="column-oertlichkeit">(.*?)</td>',
    re.DOTALL,
)


def rim_meetings(html, source, now):
    result = []
    for url, day, month, year, hour, minute, overview, place in RIM_ROW.findall(html):
        title = plain(overview).strip().rstrip(",")
        if NON_PUBLIC_BODIES.match(title):
            continue
        lines = [plain(part).strip() for part in re.split(r"<br\s*/?>", place, flags=re.IGNORECASE)]
        lines = [line for line in lines if line]
        address = next((line for line in lines if re.match(r"^\d{5}\s", line)), "")
        postcode, _, city = address.partition(" ")
        municipality = municipality_for_venue("", city=city, postcode=postcode) if address else None
        if not municipality:
            continue
        if urlsplit(unescape(url)).netloc != urlsplit(source["url"]).netloc:
            raise ValueError("External council meeting target")
        start = datetime(int(year), int(month), int(day), int(hour), int(minute), tzinfo=BERLIN)
        venue = ", ".join(line for line in lines if line != address) or city
        parsed = meeting(
            source, now, unescape(url), title, start, start, venue,
            municipality, postcode, None, unescape(url),
        )
        if parsed:
            result.append(parsed)
    return result


SESSIONNET_NON_PUBLIC = re.compile(
    r"^\s*(?:Kreisausschuss|Kreistagspräsidium)\b|Fraktion|Umlaufverfahren", re.IGNORECASE
)
SESSIONNET_MONTHS = (
    "Januar", "Februar", "März", "April", "Mai", "Juni",
    "Juli", "August", "September", "Oktober", "November", "Dezember",
)
SESSIONNET_TIME = re.compile(r"^(\d{1,2}):(\d{2})(?:\s*-\s*(\d{1,2}):(\d{2}))?\s*Uhr$")


def sessionnet_months(source, now):
    """Calendar months from January of the current year up to the configured lookahead."""
    local_now = now.astimezone(BERLIN)
    ahead = int(source.get("months_ahead", 15))
    if not 0 <= ahead <= 24:
        raise ValueError("SessionNet lookahead out of range")
    year, month = local_now.year, 1
    last = local_now.year * 12 + local_now.month - 1 + ahead
    while year * 12 + month - 1 <= last:
        yield year, month
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)


def sessionnet_meetings(html, source, now, year, month):
    """Parse one SessionNet month calendar (si0040.asp)."""
    heading = re.search(r'<h1 class="smc_h1">\s*Kalender\s+(\d{4})\s+([^<]+?)\s*</h1>', html)
    if not heading or (heading.group(1), unescape(heading.group(2))) != (str(year), SESSIONNET_MONTHS[month - 1]):
        raise ValueError("SessionNet calendar month mismatch")
    result, day = [], None
    for row in re.findall(r"<tr>(.*?)</tr>", html, re.DOTALL):
        marker = re.search(r'<span class="weekday">(\d{1,2})</span>', row)
        if marker:
            day = int(marker.group(1))
        cell = re.search(r'<td data-label="Sitzung"[^>]*>(.*?)</td>', row, re.DOTALL)
        heading_div = cell and re.search(r'<div class="smc-el-h ">(.*?)</div>', cell.group(1), re.DOTALL)
        if not heading_div:
            continue
        if day is None:
            raise ValueError("SessionNet session without day")
        title = plain(heading_div.group(1)).strip()
        if not title or SESSIONNET_NON_PUBLIC.search(title):
            continue
        items = [
            plain(re.sub(r"<br\s*/?>", " ", item, flags=re.IGNORECASE)).replace("\xa0", " ").strip()
            for item in re.findall(r'<li class="list-inline-item">(.*?)</li>', cell.group(1), re.DOTALL)
        ]
        times = [SESSIONNET_TIME.match(item) for item in items]
        clock = next((match for match in times if match), None)
        place = next((item for item, match in zip(items, times) if not match and item), "")
        if not clock or not place:
            continue
        postcode = re.search(r"\b(\d{5})\b", place)
        if postcode and postcode.group(1) not in POSTCODES:
            continue
        municipality = municipality_for_venue(place)
        if not municipality:
            continue
        link = re.search(r'href="(si0057\.asp\?__ksinr=\d+)"', heading_div.group(1))
        dated = re.search(r'title="[^"]*?(\d{2})\.(\d{2})\.(\d{4})"', heading_div.group(1))
        if dated and (int(dated.group(1)), int(dated.group(2)), int(dated.group(3))) != (day, month, year):
            raise ValueError("SessionNet session date conflicts with calendar")
        url = urljoin(source["url"], unescape(link.group(1))) if link else source.get("page_url", source["url"])
        if not same_site(url, source):
            raise ValueError("External council meeting target")
        start = datetime(year, month, day, int(clock.group(1)), int(clock.group(2)), tzinfo=BERLIN)
        end = start
        if clock.group(3):
            end = max(start, start.replace(hour=int(clock.group(3)), minute=int(clock.group(4))))
        key = url if link else f"{year}-{month:02d}-{day:02d}T{start:%H%M} {title}"
        parsed = meeting(
            source, now, key, title, start, end, " ".join(place.split()), municipality,
            postcode.group(1) if postcode else None, None, url,
        )
        if parsed:
            result.append(parsed)
    return result


async def import_council_meetings(conn, client, source):
    now = current_time()
    fetch = Fetcher(conn, client, source)
    if source["format"] == "oparl":
        url, events, pages = source["url"], [], 0
        while url and pages < MAX_PAGES:
            if urlsplit(url).netloc != urlsplit(source["url"]).netloc:
                raise ValueError("External OParl pagination target")
            body = (await fetch(url)).json()
            events.extend(oparl_meetings(body, source, now))
            url = (body.get("links") or {}).get("next")
            pages += 1
        if url:
            raise ValueError("OParl pagination unbounded")
    elif source["format"] == "rim":
        events = rim_meetings((await fetch()).text, source, now)
    elif source["format"] == "sessionnet":
        events = []
        for year, month in sessionnet_months(source, now):
            page = f"{source['url']}?__cjahr={year}&__cmonat={month}"
            events.extend(sessionnet_meetings((await fetch(page)).text, source, now, year, month))
    else:
        raise ValueError("Unknown council meeting format")
    unique = {item["id"]: item for item in events}
    await publish_source_events(conn, source, list(unique.values()), fetch, now)


assert set(PLACES) >= set(POSTCODES.values())
