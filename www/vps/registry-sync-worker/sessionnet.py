"""SessionNet (Somacos) Bürgerinformationssystem: calendar, agendas and records.

Only what the public HTML pages show is read. Person pages (occupation,
e-mail) are never requested; members are published with name, party,
parliamentary group and function only. Documents are linked, not mirrored.
"""

import hashlib
import json
import re
from datetime import UTC, datetime
from html import unescape
from urllib.parse import urljoin, urlsplit

from biblis_events import plain
from municipal_events import BERLIN, PLACES

MONTHS = (
    "Januar", "Februar", "März", "April", "Mai", "Juni",
    "Juli", "August", "September", "Oktober", "November", "Dezember",
)
TIME = re.compile(r"^(\d{1,2}):(\d{2})(?:\s*-\s*(\d{1,2}):(\d{2}))?\s*Uhr$")
NON_PUBLIC = re.compile(
    r"^\s*(?:Kreisausschuss|Kreistagspräsidium)\b|Fraktion|Umlaufverfahren", re.IGNORECASE
)
WRITTEN_PROCEDURE = re.compile(r"Umlaufverfahren", re.IGNORECASE)
DOCUMENT_KINDS = {
    "EI": "Einladung", "BM": "Öffentliche Bekanntmachung", "VO": "Vorlage",
    "NI": "Niederschrift", "KR": "Kreisrecht", "DZT": "Tischvorlage",
}
MAX_SESSIONS = 400


def page(html, name):
    """Guard against redirects to another SessionNet view (e.g. an error page)."""
    if f"smc_page_{name}_" not in html:
        raise ValueError(f"SessionNet page {name} expected")
    return html


def text(fragment):
    value = re.sub(r"<br\s*/?>", " ", fragment, flags=re.IGNORECASE)
    return " ".join(plain(value).replace("\xa0", " ").split())


def site_url(source, href):
    url = urljoin(source["url"], unescape(href))
    parts, base = urlsplit(url), urlsplit(source["url"])
    if parts.scheme != "https" or parts.netloc != base.netloc:
        raise ValueError("External SessionNet link")
    return url


def months(source, now):
    """Calendar months from months_back (default: January) up to months_ahead."""
    local = now.astimezone(BERLIN)
    ahead = int(source.get("months_ahead", 15))
    back = source.get("months_back")
    if not 0 <= ahead <= 24 or (back is not None and not 0 <= int(back) <= 24):
        raise ValueError("SessionNet month range out of bounds")
    current = local.year * 12 + local.month - 1
    first = current - int(back) if back is not None else local.year * 12
    for index in range(first, current + ahead + 1):
        yield index // 12, index % 12 + 1


def calendar_page(source, year, month):
    return f"{source['url']}?__cjahr={year}&__cmonat={month}"


def calendar(html, source, year, month):
    """All sessions listed in one month calendar (si0040.asp), public or not."""
    heading = re.search(r'<h1 class="smc_h1">\s*Kalender\s+(\d{4})\s+([^<]+?)\s*</h1>', html)
    if not heading or (heading.group(1), unescape(heading.group(2))) != (str(year), MONTHS[month - 1]):
        raise ValueError("SessionNet calendar month mismatch")
    result, day = [], None
    for row in re.findall(r"<tr>(.*?)</tr>", html, re.DOTALL):
        marker = re.search(r'<span class="weekday">(\d{1,2})</span>', row)
        if marker:
            day = int(marker.group(1))
        cell = re.search(r'<td data-label="Sitzung"[^>]*>(.*?)</td>', row, re.DOTALL)
        head = cell and re.search(r'<div class="smc-el-h ">(.*?)</div>', cell.group(1), re.DOTALL)
        if not head:
            continue
        if day is None:
            raise ValueError("SessionNet session without day")
        title = text(head.group(1))
        if not title:
            continue
        items = [text(item) for item in re.findall(r'<li class="list-inline-item">(.*?)</li>', cell.group(1), re.DOTALL)]
        times = [TIME.match(item) for item in items]
        clock = next((match for match in times if match), None)
        place = next((item for item, match in zip(items, times) if not match and item), None)
        link = re.search(r'href="(si0057\.asp\?__ksinr=(\d+))"', head.group(1))
        dated = re.search(r'title="[^"]*?(\d{2})\.(\d{2})\.(\d{4})"', head.group(1))
        if dated and (int(dated.group(1)), int(dated.group(2)), int(dated.group(3))) != (day, month, year):
            raise ValueError("SessionNet session date conflicts with calendar")
        start = end = None
        if clock:
            start = datetime(year, month, day, int(clock.group(1)), int(clock.group(2)), tzinfo=BERLIN)
            end = start
            if clock.group(3):
                end = max(start, start.replace(hour=int(clock.group(3)), minute=int(clock.group(4))))
        result.append({
            "id": link.group(2) if link else None,
            "title": title,
            "date": f"{year:04d}-{month:02d}-{day:02d}",
            "start": start,
            "end": end,
            "place": None if place in (None, "geplant") else place,
            "planned": place == "geplant",
            "url": site_url(source, link.group(1)) if link else None,
        })
    return result


def documents(fragment, source):
    """Document links of one SessionNet document box; no file is downloaded."""
    result, seen = [], set()
    for block in re.split(r'<div id="smcy\d+"', fragment)[1:]:
        link = re.search(r'<div class="smc-el-h[^"]*"><a\s+href="(getfile\.asp\?id=(\d+)&(?:amp;)?type=do)"[^>]*>(.*?)</a>', block, re.DOTALL)
        if not link or link.group(2) in seen:
            continue
        seen.add(link.group(2))
        kind = re.search(r'smc-doc-symbol[^"]*"[^>]*>([A-ZÄÖÜ]{2,4})</i>', block)
        code = kind.group(1) if kind else None
        result.append({
            "title": text(link.group(3)),
            "kind": DOCUMENT_KINDS.get(code, code) if code else "Anlage",
            "url": site_url(source, link.group(1)),
        })
    return result


def mentions(value):
    """The four municipalities named in a title (incl. districts and -er adjectives)."""
    folded = value.casefold()
    return sorted(
        municipality
        for municipality, names in PLACES.items()
        if any(re.search(r"(?<!\w)" + re.escape(name) + r"(?:er)?(?!\w)", folded) for name in names)
    )


def agenda(html, source):
    """Public agenda items of one session page (si0057.asp)."""
    page(html, "si0057")
    table = html.find('class="tofnum"')
    head = html[:table] if table >= 0 else html
    box = re.search(r'<div class="smc-dg-c-1-10 smc-documents[^"]*">(.*)', head, re.DOTALL)
    items = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html[table:] if table >= 0 else "", re.DOTALL):
        number = re.search(r'<td class="tofnum"><span class="badge">(.*?)</span>', row, re.DOTALL)
        subject = re.search(r'<div class="margin-bottom smc-card-header-title-simple">(.*?)</div>', row, re.DOTALL)
        if not number or not subject:
            continue
        label = text(number.group(1))
        if not label.startswith("Ö") or label == "Ö":
            continue
        title = text(subject.group(1))
        decision = re.search(r"<strong>Beschluss:</strong>(.*?)</p>", row, re.DOTALL)
        vote = re.search(r"<strong>Abstimmung:</strong>(.*?)</p>", row, re.DOTALL)
        proposal = re.search(r'href="(vo0050\.asp\?__kvonr=\d+)"[^>]*>([^<]+)</a>', row)
        docs = re.search(r'<td class="smc-t-cl991 sidocs">(.*)$', row, re.DOTALL)
        items.append({
            "number": label.removeprefix("Ö").strip(),
            "title": title,
            "decision": text(decision.group(1)) if decision else None,
            "vote": text(vote.group(1)) if vote else None,
            "proposal": {"number": text(proposal.group(2)), "url": site_url(source, proposal.group(1))} if proposal else None,
            "documents": documents(docs.group(1), source) if docs else [],
            "municipalities": mentions(title),
        })
    return {"documents": documents(box.group(1), source) if box else [], "agenda": items}


def german_date(value):
    match = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", value or "")
    return f"{match.group(3)}-{match.group(2)}-{match.group(1)}" if match else None


def bodies(html, source):
    """Committees of the current electoral term (gr0040.asp) without group-internal bodies."""
    result = []
    for row in re.findall(r'<tr class="smc-t-r-l">(.*?)</tr>', page(html, "gr0040"), re.DOTALL):
        name = re.search(r'class="[^"]*grname"><a\s+href="(kp0040\.asp\?__kgrnr=(\d+))[^"]*"[^>]*>(.*?)</a>', row, re.DOTALL)
        if not name:
            continue
        title = text(name.group(3))
        if "Fraktion" in title or WRITTEN_PROCEDURE.search(title):
            continue
        last = re.search(r'class="smc-t-cn991 silast">(.*?)</td>', row, re.DOTALL)
        upcoming = re.search(r'class="smc-t-cn991 sinext">(.*?)</td>', row, re.DOTALL)
        result.append({
            "id": name.group(2),
            "name": title,
            "public": not NON_PUBLIC.search(title),
            "last_session": german_date(text(last.group(1))) if last else None,
            "next_session": german_date(text(upcoming.group(1))) if upcoming else None,
            "url": site_url(source, name.group(1)),
        })
    if not result:
        raise ValueError("SessionNet committee list empty")
    return result


def members(html):
    """Seats of one body (kp0040.asp): name, party, group heading and function only."""
    result, group = [], None
    for row in re.findall(r'<tr class="smc-t-r-l">(.*?)</tr>', page(html, "kp0040"), re.DOTALL):
        heading = re.search(r'smcfield_puname"[^>]*>(.*?)</td>', row, re.DOTALL)
        if heading:
            group = text(heading.group(1))
            continue
        name = re.search(r'class="pename"><a[^>]*>(.*?)</a>', row, re.DOTALL)
        if not name:
            continue
        party = re.search(r'class="smc-t-cn991 pepartei">(.*?)</td>', row, re.DOTALL)
        function = re.search(r'class="smc-t-cn991 mgfunk">(.*?)</td>', row, re.DOTALL)
        result.append({
            "name": text(name.group(1)),
            "party": text(party.group(1)) or None if party else None,
            "group": group,
            "function": text(function.group(1)) or None if function else None,
        })
    if not result:
        raise ValueError("SessionNet member list empty")
    return result


def county_law(html, source):
    """Statutes listed under 'Kreisrecht' on the start page (info.asp)."""
    start = page(html, "info").find("<h3>Kreisrecht</h3>")
    if start < 0:
        return []
    end = html.find("</div></div></div></div>", start)
    section = html[start:end if end > start else None]
    return [doc | {"kind": "Kreisrecht"} for doc in documents(section, source)]


def current_proposals(html, source):
    """Proposals listed as current (vo0042.asp)."""
    result = []
    for row in re.findall(r'<tr class="smc-t-r-l">(.*?)</tr>', page(html, "vo0040"), re.DOTALL):
        link = re.search(r'<td class="volink">.*?href="(vo0050\.asp\?__kvonr=(\d+))"[^>]*>(.*?)</a>', row, re.DOTALL)
        if not link:
            continue
        title = text(link.group(3))
        docs = re.search(r'<td class="smc-t-cl991 vodocs">(.*)$', row, re.DOTALL)
        result.append({
            "id": link.group(2),
            "title": title,
            "url": site_url(source, link.group(1)),
            "documents": documents(docs.group(1), source) if docs else [],
            "municipalities": mentions(title),
        })
    return result


def iso(value):
    return value.isoformat() if value else None


async def import_council_information(conn, client, source):
    """Publish agendas, decisions, committees, seats and statutes of one SessionNet site."""
    from generic_events import Fetcher
    from publications import publish

    now = datetime.now(UTC)
    fetch = Fetcher(conn, client, source)
    base = source["url"].rsplit("/", 1)[0] + "/"
    committees = bodies((await fetch(base + "gr0040.asp")).text, source)
    council = next((body for body in committees if body["name"] == source.get("council_body", "Kreistag")), None)
    if not council:
        raise ValueError("SessionNet council body missing")
    seats = members((await fetch(council["url"])).text)
    start_page = (await fetch(base + "info.asp")).text
    proposals = current_proposals((await fetch(base + "vo0042.asp")).text, source)

    sessions = []
    for year, month in months(source, now):
        sessions.extend(calendar((await fetch(calendar_page(source, year, month))).text, source, year, month))
    if len(sessions) > MAX_SESSIONS:
        raise ValueError("SessionNet sessions unbounded")
    published = []
    for session in sessions:
        if WRITTEN_PROCEDURE.search(session["title"]) or "Fraktion" in session["title"]:
            continue
        detail = {"documents": [], "agenda": []}
        if session["id"] and not NON_PUBLIC.search(session["title"]) and session["start"] and session["start"] <= now:
            detail = agenda((await fetch(session["url"])).text, source)
        place = session["place"] or ""
        published.append({
            "id": session["id"],
            "body": session["title"],
            "date": session["date"],
            "start": iso(session["start"]),
            "end": iso(session["end"]) if session["end"] != session["start"] else None,
            "place": session["place"],
            "municipalities": mentions(place),
            "status": "planned" if session["planned"] else ("held" if session["start"] and session["start"] <= now else "scheduled"),
            "public": not NON_PUBLIC.search(session["title"]),
            "url": session["url"],
            **detail,
        })
    data = {
        "body": source["organizer"],
        "portal_url": source.get("page_url", source["url"]),
        "generated_at": now.isoformat(),
        "committees": committees,
        "council": {"name": council["name"], "seats": len(seats), "members": seats},
        "sessions": published,
        "current_proposals": proposals,
        "county_law": county_law(start_page, source),
    }
    bundle = json.dumps({"source_id": source["id"], "payload_sha256": fetch.digests}, sort_keys=True).encode()
    digest = hashlib.sha256(bundle).hexdigest()
    async with conn.transaction():
        await conn.execute(
            """INSERT INTO collected_payloads(sha256,size_bytes,content_type)
            VALUES (%s,%s,'application/json') ON CONFLICT DO NOTHING""",
            (digest, len(bundle)),
        )
        await publish(conn, source, source["dataset"], data, digest, now)
        for attempt in fetch.receipts:
            await conn.execute("UPDATE collection_attempts SET status='success' WHERE id=%s", (attempt,))
    await conn.commit()
    return "success"
