from fastapi import APIRouter, Query

from app.services.alert_service import generate_alerts
from app.services.weather_service import get_current_weather


router = APIRouter(
    prefix="/api/alerts",
    tags=["Alerts"],
)


@router.get("")
async def get_alerts(
    lat: float = Query(
        17.385,
        description="Latitude",
    ),
    lon: float = Query(
        78.4867,
        description="Longitude",
    ),
    city: str = Query(
        "Hyderabad",
        description="City",
    ),
):
    weather = await get_current_weather(
        latitude=lat,
        longitude=lon,
        city=city,
    )

    alerts = generate_alerts(weather)

    return {
        "location": city,
        "alerts": alerts,
        "count": len(alerts),
        "notice": (
            "These are WeatherGPT-derived alerts based on "
            "weather data and are not official government warnings."
        ),
    }