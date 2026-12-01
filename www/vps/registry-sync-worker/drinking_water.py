"""EWR drinking-water status for the Bürstadt waterworks.

The EWR Netz waterworks page publishes a three-stage drinking-water traffic
light (green/yellow/red) for the supply from the Bürstadt waterworks
(Bürstadt, Lampertheim and most of Worms) and links the current customer
analysis as a one-page PDF. Neither is offered as structured data, so the
page text and the PDF table are parsed strictly: an unrecognised traffic
light or an analysis without its core parameters fails the run instead of
publishing a guess.
"""

import html
import io
import re
from datetime import UTC, datetime
from urllib.parse import urljoin

SUPPLIER = "EWR Netz GmbH"
WATERWORKS = "Wasserwerk Bürstadt"
SUPPLIED_AREAS = ["Bürstadt", "Lampertheim", "Worms (ohne Abenheim, Heppenheim, Pfeddersheim, Ibersheim, Rheindürkheim)"]

LEVELS = {
    "GRÜN": ("green", "gesicherte Trinkwasserversorgung"),
    "GELB": ("yellow", "angespannte Trinkwasserversorgung"),
    "ROT": ("red", "kritische Trinkwasserversorgung"),
}

MONTHS = {
    name: number
    for number, name in enumerate(
        ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli",
         "August", "September", "Oktober", "November", "Dezember"],
        start=1,
    )
}

UNITS = (
    "Anzahl / 100 ml", "pH-Einheiten", "mg/l O2", "µS/cm", "μS/cm",
    "µg/l", "μg/l", "mg/l", "mmol/l", "°dH", "NTU", "m-1", "SZ",
)
UNIT_RE = "|".join(re.escape(u) for u in UNITS)
ROW_RE = re.compile(
    rf"^(?P<number>\d{{5}}(?:/\d{{5}})?)\s+(?P<name>.+?)\s+(?P<unit>{UNIT_RE})\s+"
    r"(?P<value>(?:<\s*)?[\d.,]+|einwandfrei|n\.b\.)(?:\s+(?P<limit>.+))?$"
)
UNITLESS_ROW_RE = re.compile(
    r"^(?P<number>\d{5})\s+(?P<name>Koloniezahl bei \d+\s*°C)\s+(?P<value>[\d.,]+)(?:\s+(?P<limit>.+))?$"
)
SECONDARY_RE = re.compile(rf"^(?P<unit>{UNIT_RE})\s+(?P<value>[\d.,]+)$")

# Parameters whose absence means the PDF layout changed.
REQUIRED_PARAMETERS = {"12070", "10160", "10210", "14121"}


def _text(body):
    page = body.decode("utf-8", errors="replace")
    page = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", page)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page))).strip()


def _number(raw):
    raw = raw.replace("<", "").strip()
    try:
        return float(raw.replace(".", "").replace(",", ".") if "," in raw else raw)
    except ValueError:
        return None


def parse_ewr_waterworks(body, page_url):
    """Return the current traffic light, hardness ranges and the Worms analysis PDF URL."""
    text = _text(body)
    match = re.search(r"steht die EWR-Trinkwasser-Ampel auf\s+(GRÜN|GELB|ROT)\b", text, re.IGNORECASE)
    if not match:
        raise ValueError("EWR drinking-water traffic light not found")
    label = match.group(1).upper()
    level, meaning = LEVELS[label]

    hardness = []
    hard = re.search(r"„(hart|mittel|weich)“ in Worms", text)
    hard_value = re.search(r"\((\d+(?:,\d+)?)\s*°dH Worms\)", text)
    if hard and hard_value:
        hardness.append({"area": "Worms, Bürstadt, Lampertheim", "range": hard.group(1),
                         "total_hardness_dh": _number(hard_value.group(1))})

    raw = body.decode("utf-8", errors="replace")
    links = re.findall(r'href="([^"]*Kundenanalyse_Worms_Stand_(\d{4}-\d{2}-\d{2})\.pdf)"', raw)
    analysis = None
    if links:
        href, published = max(links, key=lambda item: item[1])
        analysis = {"url": urljoin(page_url, html.unescape(href)), "published_on": published}

    return {
        "level": level,
        "label": label,
        "meaning": meaning,
        "hardness": hardness,
        "analysis": analysis,
    }


def parse_ewr_analysis(body):
    """Parse the EWR one-page analysis table into parameter rows."""
    from pypdf import PdfReader
    from pypdf.errors import PyPdfError

    try:
        reader = PdfReader(io.BytesIO(body))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except PyPdfError as exc:
        raise ValueError("EWR analysis is not a readable PDF") from exc
    stand = re.search(r"Stand\s+(" + "|".join(MONTHS) + r")\s+(\d{4})", text)
    sampled = f"{stand.group(2)}-{MONTHS[stand.group(1)]:02d}" if stand else None

    rows = []
    for line in (raw.strip() for raw in text.splitlines()):
        match = ROW_RE.match(line) or UNITLESS_ROW_RE.match(line)
        if match:
            value = match.group("value")
            rows.append({
                "id": match.group("number"),
                "parameter": match.group("name").strip(),
                "unit": (match.groupdict().get("unit") or "KBE/ml").replace("μ", "µ"),
                "value": _number(value),
                "value_text": re.sub(r"\s+", " ", value),
                "below_detection_limit": value.startswith("<"),
                "limit": re.sub(r"\s+\d\)$", "", (match.group("limit") or "").strip()) or None,
            })
            continue
        secondary = SECONDARY_RE.match(line)
        if secondary and rows and rows[-1]["unit"] == "°dH" and "secondary" not in rows[-1]:
            rows[-1]["secondary"] = {"unit": secondary.group("unit"), "value": _number(secondary.group("value"))}

    seen = {row["id"] for row in rows}
    if not REQUIRED_PARAMETERS <= seen:
        raise ValueError("EWR analysis is missing required parameters")
    return sampled, rows


async def import_ewr_drinking_water(conn, client, source):
    """Publish the traffic light and, when linked, the current Worms/Bürstadt analysis."""
    from publications import acquire, publish

    response, digest, attempt_id = await acquire(conn, client, source)
    observed = datetime.now(UTC)
    status = parse_ewr_waterworks(response.content, source["url"])

    analysis_rows = None
    analysis = status["analysis"]
    if analysis:
        pdf, pdf_digest, pdf_attempt = await acquire(conn, client, source, analysis["url"])
        sampled, analysis_rows = parse_ewr_analysis(pdf.content)
        analysis["sampled_month"] = sampled
        published = datetime.fromisoformat(analysis["published_on"]).replace(tzinfo=UTC)

    record = {
        "id": "ewr-wasserwerk-buerstadt",
        "supplier": SUPPLIER,
        "waterworks": WATERWORKS,
        "supplied_areas": ", ".join(SUPPLIED_AREAS),
        "traffic_light": status["level"],
        "traffic_light_label": status["label"],
        "meaning": status["meaning"],
        "observed_at": observed.isoformat(),
    }
    for entry in status["hardness"]:
        record["hardness_range"] = entry["range"]
        record["total_hardness_dh"] = entry["total_hardness_dh"]
    if analysis:
        record["analysis_published_on"] = analysis["published_on"]
        record["analysis_sampled_month"] = analysis["sampled_month"]
        record["analysis_url"] = analysis["url"]

    async with conn.transaction():
        await publish(conn, source, "environment/drinking-water/status", [record], digest, observed)
        if analysis_rows is not None:
            analysis_source = {**source, "url": analysis["url"],
                               "max_age_seconds": source.get("analysis_max_age_seconds", 34560000)}
            for row in analysis_rows:
                row["sampled_month"] = analysis["sampled_month"]
            await publish(conn, analysis_source, "environment/drinking-water/analysis",
                          analysis_rows, pdf_digest, published)
            await conn.execute("UPDATE collection_attempts SET status='success' WHERE id=%s", (pdf_attempt,))
        await conn.execute("UPDATE collection_attempts SET status='success' WHERE id=%s", (attempt_id,))
    await conn.commit()
