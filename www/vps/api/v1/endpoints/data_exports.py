"""Public related-table samples and bounded-memory streaming ZIP downloads."""

import csv
import io
import json
import os
import tempfile
import zipfile
from datetime import UTC, date, datetime, timedelta
from typing import Literal

import pyarrow.parquet as pq
from dependencies import get_db_pool
from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
from parquet_exports import parquet_bytes, schema_for, write_parquet
from psycopg.errors import QueryCanceled, UndefinedTable
from starlette.responses import Response, StreamingResponse

router = APIRouter(tags=["Downloads Public"])
SAMPLE_SIZE = 300

# A hidden/deleted legacy sensor must stay hidden even during the core migration.
PUBLIC = """NOT e.is_hidden AND e.metadata->>'legacy_deleted' IS DISTINCT FROM 'true'
    AND e.entity_type <> 'inaturalist_observation'
    AND (e.id NOT LIKE 'sensor:%%' OR EXISTS (
        SELECT 1 FROM sensor_metadata s WHERE s.id=substr(e.id,8) AND NOT s.is_hidden))"""
MOBILITY = """(e.entity_type IN ('movement','corridor','road_segment','truck_parking',
    'service_trip','bus','train','waste','parking','parking_spot','parking_group','bike','bike_station','charging_station')
    OR d.metric IN ('traffic_flow','traffic_count','vehicle_count','parking_occupied',
        'parking_free','parking_capacity','parking_occupancy_pct') OR d.metric LIKE 'traffic_%%'
    OR d.source_id IN ('autobahn_api','tomtom_flow','rast_monitor'))"""
# Old UI projections mirror a physical series that also has a native canonical
# definition. Export that series once: skip a projection reading (d, r) only if the
# native series has the identical time, value and quality; unmatched history stays.
# Same rules as archive-worker/canonical.mjs, plus the WSV gauge, which the
# environment collector writes as water-gauge:<id> and as legacy sensor <id>.
NOT_PROJECTION_COPY = """NOT (d.entity_id LIKE 'sensor:%%'
    AND d.source_id='legacy-sensor:'||substr(d.entity_id,8) AND d.basis='unknown' AND d.dimensions='{}'
    AND EXISTS (SELECT 1 FROM measurement_definitions nd JOIN readings nr ON nr.measurement_id=nd.id
        JOIN entities ne ON ne.id=nd.entity_id
        WHERE nr.observed_at=r.observed_at AND nr.value=r.value AND nr.quality=r.quality
            AND NOT ne.is_hidden AND ne.metadata->>'legacy_deleted' IS DISTINCT FROM 'true'
            AND nd.metric=d.metric AND nd.unit=d.unit AND (
                (nd.entity_id='water-gauge:'||substr(d.entity_id,8) AND nd.source_id='environment-pegel'
                    AND nd.basis='observed')
                OR (d.entity_id LIKE 'sensor:ttn-gw-%%' AND d.metric='online_status' AND d.unit='state'
                    AND nd.entity_id='lora:gateway:'||substr(d.entity_id,15) AND nd.source_id='ttnmapper'
                    AND nd.basis='observed' AND nd.dimensions='{}')
                OR (d.entity_id LIKE 'sensor:osem-%%' AND nd.entity_id=d.entity_id
                    AND nd.source_id=d.source_id AND nd.basis='observed' AND nd.dimensions ? 'sensor_id'))))"""
TEMPERATURE = """(d.metric ILIKE '%%temperature%%' OR d.metric IN ('temp','air_temp','soil_temp'))"""

ENTITY_COLUMNS = ('id', 'name', 'entity_type', 'metadata')
DEFINITION_COLUMNS = ('id', 'entity_id', 'metric', 'unit', 'source_id', 'basis',
                      'dimensions', 'semantics', 'minimum', 'maximum')
READING_COLUMNS = ('measurement_id', 'observed_at', 'value', 'quality', 'collected_at',
                   'period_start', 'period_end', 'provenance', 'revision')
CLOSURE_COLUMNS = ('id', 'municipality', 'district', 'street_name', 'location_from',
                   'location_to', 'closure_type', 'status', 'start_time', 'end_time',
                   'is_active', 'reason', 'description', 'detour', 'coordinates', 'source', 'source_url')
INCIDENT_COLUMNS = ('id', 'road_name', 'direction', 'location_from', 'location_to',
                    'start_time', 'end_time', 'last_seen_at', 'is_active', 'delay_seconds',
                    'delay_kind', 'length_meters', 'severity', 'cause_type', 'description',
                    'coordinates', 'source', 'source_category')


def csv_value(value):
    if value is None:
        return ''
    if isinstance(value, datetime):
        return value.astimezone(UTC).isoformat()
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False, separators=(',', ':'))
    if isinstance(value, str) and (value.lstrip().startswith(('=', '+', '-', '@'))
                                  or value.startswith(('\t', '\r', '\n'))):
        return "'" + value
    # Decimal is deliberately not converted to float: retain database precision.
    return str(value).lower() if isinstance(value, bool) else str(value)


def csv_bytes(rows, columns):
    output = io.StringIO(newline='')
    writer = csv.writer(output)
    writer.writerow(columns)
    writer.writerows([csv_value(row.get(column)) for column in columns] for row in rows)
    return ('\ufeff' + output.getvalue()).encode('utf-8')


def package(tables, *, sample, topic, start, end, generated_at, output_format='csv'):
    manifest = {
        'generated_at': generated_at.isoformat(), 'sample': sample, 'topic': topic,
        'start_inclusive': start.isoformat() if start else None,
        'end_exclusive': end.isoformat() if end else None,
        'tables': {name: len(rows) for name, (rows, _) in tables.items()},
        'format': output_format,
    }
    readme = """HackTheRied – Datenpaket

entities: Messpunkte/Objekte. id ist der Schlüssel.
measurement_definitions: Messgrößen. entity_id verweist auf entities.id.
readings: Messwerte. measurement_id verweist auf measurement_definitions.id.
Nur zu den exportierten Messwerten gehörende Messgrößen und Objekte sind enthalten.
metadata und dimensions sind JSON; leere Zellen sind fehlende Werte, keine Nullen.
value behält die Dezimalgenauigkeit; Zeitstempel sind UTC. basis unterscheidet
Beobachtungen, Meldungen, Modelle und Fahrplanprognosen; quality die Datenqualität.
Eine Stichprobe enthält höchstens einen zuletzt gespeicherten Wert je Messgröße.
Sie zeigt die Datenstruktur und ist weder eine Zeitreihe noch eine repräsentative Statistik.

Falls vorhanden: street_closures und traffic_incidents enthalten gespeicherte
Meldungen mit einem den Exportzeitraum überlappenden Gültigkeitszeitraum.
Diese Dateien sind ergänzende Veröffentlichungen, keine künstlichen Messwerte.
Die Meldungen zeigen den zuletzt gespeicherten Stand, keine historische Versionsfolge.
Mobilität enthält skalare Verkehrs-, Park-, Lade- und Bewegungsdaten sowie Meldungen;
GTFS-Fahrplandateien und Satellitenbilder sind nicht Bestandteil dieses Pakets.

manifest.json nennt Umfang, Auswahl und Erstellungszeit. Themen-Exporte sind vollständig
für die Auswahl im kanonischen Drei-Tabellen-Bestand zum Exportzeitpunkt. Noch nicht
migrierte Daten sind nicht enthalten. Themen-Exporte werden ohne Zeilenlimit gestreamt. Temperaturen können Luft-, Boden- und Modellwerte umfassen;
beachte metric, dimensions und basis für die Interpretation.

Quellen und Nutzungsbedingungen: siehe /quellen auf der Projektwebsite
Beachte die Lizenzen und Namensnennung der jeweiligen Originalquelle (source_id).
Text mit Formelzeichen wird für Tabellenprogramme mit einem Apostroph geschützt.
"""
    output = io.BytesIO()
    compression = zipfile.ZIP_STORED if output_format == 'parquet' else zipfile.ZIP_DEFLATED
    with zipfile.ZipFile(output, 'w', compression=compression) as archive:
        for name, (rows, columns) in tables.items():
            if output_format == 'parquet':
                archive.writestr(f'{name}.parquet', parquet_bytes(rows, columns))
            else:
                archive.writestr(f'{name}.csv', csv_bytes(rows, columns))
        archive.writestr('manifest.json', json.dumps(manifest, ensure_ascii=False, indent=2))
        archive.writestr('README.txt', readme)
    return output.getvalue()


def export_range(start, end, sample):
    if sample:
        return None, None
    if start is None or end is None or end == date.max or start > end or (end - start).days >= 31:
        raise HTTPException(400, 'Bitte einen gültigen Zeitraum von höchstens 31 Tagen wählen.')
    return (datetime.combine(start, datetime.min.time(), UTC),
            datetime.combine(end + timedelta(days=1), datetime.min.time(), UTC))


class ZipBuffer(io.RawIOBase):
    """Unseekable ZIP sink: retain only the compressed output of one DB batch."""
    def __init__(self):
        self.chunks = []
        self.position = 0

    def writable(self):
        return True

    def tell(self):
        return self.position

    def write(self, data):
        self.chunks.append(data)
        self.position += len(data)
        return len(data)

    def take(self):
        data = b''.join(self.chunks)
        self.chunks.clear()
        return data


def topic_condition(topic):
    conditions = {
        'temperature': TEMPERATURE,
        'mobility': MOBILITY,
        'humidity': "(d.metric IN ('humidity','relative_humidity','air_humidity'))",
        'precipitation': "(d.metric ILIKE '%%precipitation%%' OR d.metric IN ('rain','rainfall','rain_rate'))",
        'water': "(d.metric ILIKE '%%water_level%%' OR d.metric IN ('discharge','water_flow','water_level_delta'))",
        'soil': "(d.metric ILIKE 'soil_%%' OR d.metric IN ('soilTemp','soilMoisture'))",
    }
    return conditions.get(topic, 'TRUE')


def export_queries(topic, start, end):
    """Fixed table/column names; all user input is passed as query parameters."""
    scope = f"{PUBLIC} AND {topic_condition(topic)}"
    if topic == 'roadworks':
        scope += ' AND FALSE'
    matching = f"""SELECT d.id FROM measurement_definitions d JOIN entities e ON e.id=d.entity_id
        WHERE {scope} AND EXISTS (SELECT 1 FROM readings r WHERE r.measurement_id=d.id
            AND r.observed_at >= %s AND r.observed_at < %s AND {NOT_PROJECTION_COPY})"""
    queries = [
        ('entities', ENTITY_COLUMNS, f"""SELECT e.id,e.name,e.entity_type,e.metadata FROM entities e
            WHERE EXISTS (SELECT 1 FROM measurement_definitions linked
                WHERE linked.entity_id=e.id AND linked.id IN ({matching})) ORDER BY e.id""", (start, end)),
        ('measurement_definitions', DEFINITION_COLUMNS,
            f'SELECT * FROM measurement_definitions WHERE id IN ({matching}) ORDER BY id', (start, end)),
        ('readings', READING_COLUMNS, f"""SELECT r.* FROM readings r
            JOIN measurement_definitions d ON d.id=r.measurement_id JOIN entities e ON e.id=d.entity_id
            WHERE {scope} AND r.observed_at >= %s AND r.observed_at < %s AND {NOT_PROJECTION_COPY}
            ORDER BY r.observed_at,r.measurement_id""", (start, end)),
    ]
    if topic in {'all', 'mobility', 'roadworks'}:
        for table, columns in (('street_closures', CLOSURE_COLUMNS), ('traffic_incidents', INCIDENT_COLUMNS)):
            condition = "AND cause_type IN ('roadwork','roadworks','closure')" if topic == 'roadworks' and table == 'traffic_incidents' else ''
            queries.append((table, columns, f"""SELECT {','.join(columns)} FROM {table}
                WHERE start_time < %s AND (end_time IS NULL OR end_time >= %s)
                {condition} ORDER BY start_time,id""", (end, start)))
    return queries


async def stream_export(pool, topic, start, end):
    """One read snapshot; cursors bound memory regardless of the reading count.

    A failed or interrupted stream has no manifest/completed ZIP directory and
    must be retried. Cleanup releases the snapshot on disconnect or failure.
    """
    sink = ZipBuffer()
    async with pool.connection() as conn, conn.transaction():
        await conn.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY')
        await conn.execute("SET LOCAL statement_timeout = '600s'")
        generated_at = (await (await conn.execute('SELECT transaction_timestamp() AS time')).fetchone())['time']
        counts = {}
        archive = zipfile.ZipFile(sink, 'w', compression=zipfile.ZIP_DEFLATED)
        try:
            for index, (name, columns, statement, params) in enumerate(export_queries(topic, start, end)):
                counts[name] = 0
                with archive.open(f'{name}.csv', 'w', force_zip64=True) as output:
                    output.write(csv_bytes([], columns))
                    yield sink.take()
                    async with conn.cursor(name=f'public_export_{index}') as cursor:
                        await cursor.execute(statement, params)
                        while batch := await cursor.fetchmany(1000):
                            output.write(csv_bytes(batch, columns).split(b'\r\n', 1)[1])
                            counts[name] += len(batch)
                            if chunk := sink.take():
                                yield chunk
                if chunk := sink.take():
                    yield chunk
            # Reuse the same documentation and manifest format as the sample.
            documentation = package({}, sample=False, topic=topic, start=start, end=end, generated_at=generated_at)
            with zipfile.ZipFile(io.BytesIO(documentation)) as reference:
                archive.writestr('README.txt', reference.read('README.txt'))
                manifest = json.loads(reference.read('manifest.json'))
            manifest['tables'] = counts
            manifest['complete'] = True
            archive.writestr('manifest.json', json.dumps(manifest, ensure_ascii=False, indent=2))
        finally:
            archive.close()
        if chunk := sink.take():
            yield chunk


async def stream_parquet_export(pool, topic, start, end):
    """Write typed Parquet row groups to disk, then stream the completed ZIP."""
    with tempfile.TemporaryDirectory(prefix='ried-parquet-') as directory:
        counts = {}
        generated_at = None
        zip_path = os.path.join(directory, 'export.zip')
        async with pool.connection() as conn, conn.transaction():
            await conn.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY')
            await conn.execute("SET LOCAL statement_timeout = '600s'")
            generated_at = (await (await conn.execute('SELECT transaction_timestamp() AS time')).fetchone())['time']
            paths = []
            for index, (name, columns, statement, params) in enumerate(export_queries(topic, start, end)):
                path = os.path.join(directory, f'{name}.parquet')
                count = 0
                writer = pq.ParquetWriter(path, schema_for(columns), compression='zstd')
                try:
                    async with conn.cursor(name=f'public_parquet_export_{index}') as cursor:
                        await cursor.execute(statement, params)
                        while batch := await cursor.fetchmany(1000):
                            write_parquet(writer, batch, columns)
                            count += len(batch)
                finally:
                    writer.close()
                paths.append((name, path))
                counts[name] = count
        manifest = {
            'generated_at': generated_at.isoformat(), 'sample': False, 'topic': topic,
            'start_inclusive': start.isoformat(), 'end_exclusive': end.isoformat(),
            'tables': counts, 'format': 'parquet', 'compression': 'zstd',
            'timestamp_timezone': 'UTC', 'timestamp_resolution': 'microseconds',
            'exact_numeric_storage': 'text',
            'complete': True,
        }
        with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_STORED) as archive:
            for name, path in paths:
                archive.write(path, f'{name}.parquet')
            archive.writestr('manifest.json', json.dumps(manifest, ensure_ascii=False, indent=2))
            archive.writestr('README.txt', 'HackTheRied – Parquet data package\n\nTables use typed UTC timestamps and booleans. IDs and decimal values are text to retain exact values. Structured JSON fields are JSON text. See /quellen for sources and licences.\n')
        source = await run_in_threadpool(open, zip_path, 'rb')
        try:
            while chunk := await run_in_threadpool(source.read, 1024 * 1024):
                yield chunk
        finally:
            source.close()


@router.get('/downloads', summary='Download related public data tables as CSV or Parquet ZIP')
async def download_data(
    topic: Literal['all', 'temperature', 'mobility', 'roadworks', 'humidity', 'precipitation', 'water', 'soil'] = 'all',
    sample: bool = False, start: date | None = None, end: date | None = None,
    check: bool = False, format: Literal['csv', 'parquet'] = 'csv', pool=Depends(get_db_pool),
):
    start_time, end_time = export_range(start, end, sample)
    if sample:
        topic = 'all'
    try:
        async with pool.connection() as conn, conn.transaction():
            await conn.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY')
            await conn.execute("SET LOCAL statement_timeout = '600s'")
            if not sample:
                queries = export_queries(topic, start_time, end_time)
                # Validate that there is data before the browser starts a download.
                # Only check the reading/meldung queries, not repeated metadata joins.
                exists = False
                for _, _, statement, params in queries[2:]:
                    if await (await conn.execute(statement.rsplit(' ORDER BY', 1)[0] + ' LIMIT 1', params)).fetchone():
                        exists = True
                        break
                if not exists:
                    raise HTTPException(404, 'Für diese Auswahl sind keine öffentlichen Daten im Exportbestand vorhanden.')
                if check:
                    return Response('{"available":true}', media_type='application/json', headers={'Cache-Control': 'no-store'})
            else:
                generated_at = (await (await conn.execute('SELECT transaction_timestamp() AS time')).fetchone())['time']
                readings = await (await conn.execute(f"""SELECT r.* FROM measurement_definitions d
                    JOIN entities e ON e.id=d.entity_id
                    JOIN latest_readings l ON l.measurement_id=d.id
                    JOIN readings r ON r.measurement_id=l.measurement_id AND r.observed_at=l.observed_at
                    WHERE {PUBLIC} AND {NOT_PROJECTION_COPY} ORDER BY md5(d.id::text) LIMIT %s""", (SAMPLE_SIZE,))).fetchall()
                if not readings:
                    raise HTTPException(404, 'Für diese Auswahl sind keine öffentlichen Daten im Exportbestand vorhanden.')
                if check:
                    return Response('{"available":true}', media_type='application/json', headers={'Cache-Control': 'no-store'})
                ids = sorted({r['measurement_id'] for r in readings})
                definitions = await (await conn.execute(
                    'SELECT * FROM measurement_definitions WHERE id=ANY(%s::bigint[]) ORDER BY id', (ids,))).fetchall()
                entities = await (await conn.execute(
                    'SELECT id,name,entity_type,metadata FROM entities WHERE id=ANY(%s::text[]) ORDER BY id',
                    (sorted({d['entity_id'] for d in definitions}),))).fetchall()
                tables = {"entities": (entities, ENTITY_COLUMNS),
                              "measurement_definitions": (definitions, DEFINITION_COLUMNS),
                              "readings": (readings, READING_COLUMNS)}
    except UndefinedTable:
        raise HTTPException(503, 'Der Drei-Tabellen-Export ist auf dem Backend noch nicht eingerichtet.') from None
    except QueryCanceled:
        raise HTTPException(503, 'Die Auswahl dauert zu lange. Bitte den Zeitraum eingrenzen.') from None
    filename = f'hack-the-ried-{ "sample" if sample else topic + "-" + start.isoformat() + "-" + end.isoformat() }.{format}.zip'
    headers = {'Content-Disposition': f'attachment; filename="{filename}"', 'Cache-Control': 'no-store'}
    if sample:
        data = await run_in_threadpool(package, tables, sample=True, topic=topic, start=None, end=None, generated_at=generated_at, output_format=format)
        return Response(data, media_type='application/zip', headers=headers)
    if format == 'parquet':
        return StreamingResponse(stream_parquet_export(pool, topic, start_time, end_time), media_type='application/zip', headers=headers)
    return StreamingResponse(stream_export(pool, topic, start_time, end_time), media_type='application/zip', headers=headers)
