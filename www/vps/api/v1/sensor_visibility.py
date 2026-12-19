"""Keep canonical sensor visibility aligned with the admin-managed station metadata.

The public map reads ``sensor_metadata.is_hidden``; MCP and downloads read
``entities.is_hidden`` of ``sensor:<id>``. Every write of the metadata flag must
update the canonical entity in the same transaction. A missing entity is not
created here; its first canonical write inherits the metadata flag.
"""

SYNC_ENTITY_VISIBILITY = """UPDATE entities SET is_hidden=%s, updated_at=NOW()
    WHERE id='sensor:'||%s AND is_hidden IS DISTINCT FROM %s"""

# New canonical sensor entities inherit an existing station's visibility; devices
# without metadata stay hidden until an administrator publishes them.
INHERITED_VISIBILITY = "COALESCE((SELECT is_hidden FROM sensor_metadata WHERE id=%s), TRUE)"


# TTN gateway stations (ttn-gw-*) are legacy projections of the canonical
# lora:gateway:* entities. Their sensor:* copies stay hidden so MCP and downloads
# do not list every gateway twice; the map keeps reading sensor_metadata.
PROJECTION_PREFIXES = ("ttn-gw-",)


def is_projection(sensor_id: str) -> bool:
    return sensor_id.startswith(PROJECTION_PREFIXES)


async def sync_entity_visibility(conn, sensor_id: str, is_hidden: bool) -> None:
    """Mirror one station's metadata visibility onto its canonical entity."""
    if is_projection(sensor_id):
        return
    await conn.execute(SYNC_ENTITY_VISIBILITY, (is_hidden, sensor_id, is_hidden))
