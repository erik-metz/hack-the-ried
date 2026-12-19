from endpoints import (
    archives,
    bikes,
    buses,
    collected,
    data_exports,
    environment_measurements,
    fuel,
    gateways,
    gps_tracker,
    hackathon,
    map_sensors,
    mcp,
    newsletter,
    pitch,
    qr_scans,
    quest,
    quest_mail,
    reference_data,
    satellite,
    satellite_tracking,
    sensor_integrations,
    sensors,
    sky,
    social_daily_life,
    street_closures,
    telemetry,
    traffic,
    ttn_integrations,
    waste_trucks,
)
from fastapi import APIRouter

api_router = APIRouter()
api_router.include_router(reference_data.router)
api_router.include_router(gateways.router)
api_router.include_router(gps_tracker.router)
api_router.include_router(mcp.router)
api_router.include_router(environment_measurements.router)
api_router.include_router(newsletter.router)
api_router.include_router(quest_mail.router)
api_router.include_router(quest.router)
api_router.include_router(hackathon.router)
api_router.include_router(collected.router)
api_router.include_router(satellite.router)
api_router.include_router(satellite_tracking.router)
api_router.include_router(sky.router)
api_router.include_router(sensors.router, tags=["Sensors Metadata"])
api_router.include_router(sensor_integrations.router)
api_router.include_router(ttn_integrations.router)
api_router.include_router(telemetry.router, tags=["Telemetry Data"])
api_router.include_router(archives.router)
api_router.include_router(data_exports.router)
api_router.include_router(map_sensors.router)
api_router.include_router(pitch.router)
api_router.include_router(qr_scans.router)
api_router.include_router(waste_trucks.router)
api_router.include_router(buses.router)
api_router.include_router(bikes.router)
api_router.include_router(traffic.router)
api_router.include_router(street_closures.router)
api_router.include_router(social_daily_life.router)
api_router.include_router(social_daily_life.router, prefix="/v1")
api_router.include_router(collected.legacy_router)

api_router.include_router(fuel.router)
