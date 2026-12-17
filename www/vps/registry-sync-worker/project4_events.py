"""Project4's public calendar, restricted to explicitly located Ried events."""

import hashlib
import logging
import re
from datetime import UTC, date, datetime
from urllib.parse import urljoin, urlsplit

from adapters import classify_category, sync_cultural_events_to_db_and_publish
from dynamic_calendar import reconcile_future
from municipal_events import event_period, municipality_for_venue
from publications import acquire

LOG = logging.getLogger(__name__)
BASE = "https://project4-events.de/"
DATE = r"(\d{1,2})\.(\d{1,2})\.(\d{4})"


def period(value):
    value = value.strip()
    single = re.fullmatch(DATE, value)
    if single:
        day, month, year = map(int, single.groups())
        result = date(year, month, day)
        return result, result
    span = re.fullmatch(
        r"(\d{1,2})\.(?:(\d{1,2})\.)?(?:(\d{4}))?\s*[-–—]\s*" + DATE,
        value,
    )
    if not span:
        raise ValueError("Project4 calendar date format changed")
    day, month, year, last_day, last_month, last_year = span.groups()
    end = date(int(last_year), int(last_month), int(last_day))
    start = date(int(year or last_year), int(month or last_month), int(day))
    if end < start:
        raise ValueError("Project4 calendar range ends before start")
    return start, end


def link(value):
    if not value:
        return None
    result = urljoin(BASE, value)
    return result if urlsplit(result).scheme in {"https", "http"} else None


def project4_events(payload, source, now):
    if not isinstance(payload, dict) or any(
        not isinstance(payload.get(key), list) for key in ("own", "catering")
    ):
        raise ValueError("Project4 calendar response shape changed")
    result, identities = [], set()
    for kind in ("own", "catering"):
        for item in payload[kind]:
            if not isinstance(item, dict) or any(
                not isinstance(item.get(key), str) or not item[key].strip()
                for key in ("name", "date")
            ):
                raise ValueError("Project4 calendar event missing name or date")
            # Catering entries publish the city in the event name, not an address.
            # Multiple municipalities remain ambiguous; no organizer-address fallback.
            venue = item.get("location") or (item["name"] if kind == "catering" else "")
            postcode = re.search(r"\b(\d{5})\b", venue)
            municipality = municipality_for_venue(
                venue, postcode=postcode[1] if postcode else None
            )
            if not municipality:
                LOG.info("Project4 event excluded: outside Ried or ambiguous venue, title=%s", item["name"])
                continue
            first, last = period(item["date"])
            days = item.get("days")
            if days is not None and (not isinstance(days, list) or not days):
                raise ValueError("Project4 event days missing or invalid")
            occurrences = []
            for day in days or []:
                match = re.fullmatch(
                    r"(?:[A-Za-zÄÖÜäöü]{2,3}\.?\s+)?(\d{1,2})\.(\d{1,2})\.(\d{4})?",
                    day["date"].strip(),
                )
                if not match:
                    raise ValueError("Project4 individual date format changed")
                d, m, y = match.groups()
                candidates = [date(int(y or year), int(m), int(d)) for year in range(first.year, last.year + 1)]
                candidates = set(candidate for candidate in candidates if first <= candidate <= last)
                if len(candidates) != 1:
                    raise ValueError("Project4 individual day outside published range")
                occurrence = candidates.pop()
                occurrences.append((occurrence, occurrence, day))
            if not days:
                occurrences.append((first, last, {}))
            details = item.get("details") or {}
            for start_date, end_date, day in occurrences:
                identity = "|".join((kind, item.get("id") or item["name"], start_date.isoformat()))
                event_id = source["id"] + "-" + hashlib.sha256(identity.encode()).hexdigest()[:24]
                if event_id in identities:
                    raise ValueError("Project4 duplicate occurrence")
                identities.add(event_id)
                # "doors" is admission, not necessarily the programme start.
                # Preserve it in prose; only explicit Beginn is used as start time.
                prose = "\n".join(str(value) for value in (
                    item.get("description"), item.get("info"),
                    day.get("lineup") or item.get("lineup"),
                    details.get("doors"), day.get("price") or details.get("tickets"),
                    details.get("info"), details.get("minAge"),
                ) if value)
                clock = re.search(r"\bBeginn\s+(\d{1,2}):(\d{2})\s*Uhr", prose)
                start_clock = f"{int(clock[1]):02}:{clock[2]}:00" if clock else None
                start, end = event_period(start_date.isoformat(), start_clock, end_date.isoformat())
                if not clock:
                    prose += "\nKeine gesicherte Beginnzeit veröffentlicht; Tagesgrenzen dienen der Kalenderdarstellung."
                if kind == "catering":
                    prose += "\nProject4 Events ist hier als Catering-/Getränkeanbieter beteiligt."
                result.append({
                    "id": event_id,
                    "title": day.get("name") or item["name"],
                    "organizer": "Project4 Events GmbH & Co. KG" if kind == "own" else "",
                    "venue_name": venue,
                    "municipality": municipality,
                    "start_time": start.isoformat(),
                    "end_time": end.isoformat(),
                    "category": classify_category(item["name"], prose),
                    "description": prose.strip(),
                    "ticket_url": link(day.get("ticketLink") or details.get("ticketLink")),
                    "event_url": link(item.get("link")) or BASE + "#termine",
                    "image_url": link(item.get("image")),
                    "postal_code": postcode[1] if postcode else None,
                    "source": source["id"],
                    "is_free": "eintritt frei" in prose.casefold(),
                    "status": "past" if end < now else "scheduled",
                })
    return result


async def import_project4_events(conn, client, source):
    response, digest, attempt = await acquire(conn, client, source)
    now = datetime.now(UTC)
    events = project4_events(response.json(), source, now)
    async with conn.transaction():
        await reconcile_future(conn, source, events, now)
        await sync_cultural_events_to_db_and_publish(conn, source, events, digest, now)
        await conn.execute("UPDATE collection_attempts SET status='success' WHERE id=%s", (attempt,))
    await conn.commit()
