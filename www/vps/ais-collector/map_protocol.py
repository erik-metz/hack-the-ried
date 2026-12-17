"""Strict decoders for the authorized public map's current binary format.

Protocol generation 3 (observed from 2026-12-10): the map frame (`/api/pub/mp3`)
identifies markers by an opaque 40-bit id instead of the MMSI. The real MMSI is
only published in the ship detail JSON (`/api/pub/click3/<id>`). The selected
marker of a frame carries the provider's UTC report time, which must equal the
detail `ts`; no other time is ever used as observation time.
"""
import json
import re
import struct
from datetime import UTC, datetime

from collector import BBOX, decode, number, text

SOURCE = 'rhein-map'
DISCOVERY_PATH = '/api/pub/mp3'
DETAIL_PATH = '/api/pub/click3/'
LABEL_ZOOM = 13  # Above this zoom, every marker carries names and dimensions.
MAX_MARKERS = 10000


class ProtocolChanged(ValueError):
    """The provider answered, but not in the format this adapter understands."""


class MarkerGone(LookupError):
    """The ship left the map between discovery and selection."""


def _frame(body, zoom):
    if zoom > LABEL_ZOOM:
        raise ProtocolChanged(f'Unsupported map zoom {zoom}')
    if len(body) < 9 or body[0] != 67:
        raise ProtocolChanged('Unsupported map frame')
    header = struct.unpack_from('>H', body, 1)[0]
    if header < 8 or header + 5 > len(body):
        raise ProtocolChanged('Unsupported map header')
    low, high = struct.unpack_from('>IB', body, header)
    return header + 5, high << 32 | low


def _markers(body, zoom=10):
    """Yield every marker; the selected one has motion, name and report time."""
    offset, selected = _frame(body, zoom)
    count = 0
    while offset < len(body):
        count += 1
        if count > MAX_MARKERS or len(body) - offset < 16:
            raise ProtocolChanged('Truncated or oversized map')
        start = offset
        flags, low, high, lat, lon = struct.unpack_from('>hIBii', body, offset)
        offset += 15
        ident = high << 32 | low
        marker = {'id': ident, 'flags': flags, 'latitude': lat/600000, 'longitude': lon/600000}
        is_selected = selected != 0 and ident == selected
        if is_selected:
            if offset + 6 > len(body):
                raise ProtocolChanged('Truncated selected marker')
            course, speed = struct.unpack_from('>hh', body, offset)
            offset += 6
            marker.update(course=course/10, speed=speed/10)
        marker['age_code'] = struct.unpack_from('>b', body, offset)[0]
        offset += 1
        if is_selected:
            if offset >= len(body):
                raise ProtocolChanged('Truncated selected marker')
            length = body[offset]
            offset += 1
            if offset + length + 4 > len(body):
                raise ProtocolChanged('Truncated name')
            marker['name'] = text(body[offset:offset+length].decode('latin1'))
            offset += length
            marker['ts'] = struct.unpack_from('>i', body, offset)[0]
            offset += 4
        if ident and flags & 2:
            offset += 2  # SAR altitude; SAR is not a ship.
        if offset > len(body):
            raise ProtocolChanged('Truncated marker fields')
        marker['selected'] = is_selected
        marker['raw'] = body[start:offset]
        yield marker


def map_vessels(body, zoom=10):
    """Discovery only: map marker ages are coarse, never observation timestamps."""
    south, west, north, east = BBOX
    rows = {}
    for marker in _markers(body, zoom):
        if not marker['id'] or marker['flags'] & 2:
            continue
        if south <= marker['latitude'] <= north and west <= marker['longitude'] <= east:
            rows[marker['id']] = {'id': str(marker['id']), 'latitude': marker['latitude'],
                                  'longitude': marker['longitude'], 'age_code': marker['age_code']}
    return list(rows.values())


def selected_marker(body, ident, zoom=10):
    if str(_frame(body, zoom)[1]) != str(ident):
        raise ProtocolChanged('Map frame ignored the selected marker')
    for marker in _markers(body, zoom):
        if marker['selected']:
            return marker
    raise MarkerGone(ident)


def position(frame_body, detail_body, ident, now=None, zoom=10):
    """Pair the selected marker with provider detail of the same UTC report time.

    Returns (sample or None, selected marker); the marker's raw row is archived.
    """
    marker = selected_marker(frame_body, ident, zoom)
    details = json.loads(detail_body)
    if not isinstance(details, dict):
        raise ProtocolChanged('Unsupported ship detail')
    if 'ts' not in details or 'mmsi' not in details:
        raise ProtocolChanged('Ship detail lacks mmsi or ts')
    if details['ts'] != marker['ts']:
        raise ValueError('Location and details timestamps differ')
    mmsi = str(details['mmsi'])
    if not re.fullmatch(r'[1-9]\d{8}', mmsi):
        return None, marker  # Base stations, AtoN and placeholder ids are not ships.
    speed = number(details.get('ss'), 0, 102.2)
    course = number(details.get('cu'), 0, 359.9)
    event = {'MessageType': 'PositionReport', 'MetaData': {'MMSI': mmsi,
        'ShipName': text(details.get('name')) or marker['name'],
        'time_utc': datetime.fromtimestamp(marker['ts'], UTC).isoformat()},
        'Message': {'PositionReport': {'Latitude': marker['latitude'], 'Longitude': marker['longitude'],
            'Sog': speed, 'Cog': course}}}
    sample = decode(event, now)
    if sample:
        for key, value in [('length_m', number(details.get('al'), 1, 500)),
                           ('beam_m', number(details.get('aw'), 1, 126)),
                           ('destination', text(details.get('dest')))]:
            if value is not None and value != '':
                sample['details'][key] = value
    return sample, marker
