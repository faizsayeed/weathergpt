from fastapi import APIRouter, HTTPException, Query

from app.services.weather_service import (
    get_current_weather,
    get_forecast,
)


router = APIRouter(
    prefix="/api/weather",
    tags=["Weather"],
)


@router.get("/current")
async def current_weather(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
    city: str | None = Query(
        None,
        description="Optional city name",
    ),
):
    try:
        return await get_current_weather(
            latitude=lat,
            longitude=lon,
            city=city,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to retrieve weather: {exc}",
        )


@router.get("/forecast")
async def weather_forecast(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
    city: str | None = Query(
        None,
        description="Optional city name",
    ),
):
    try:
        return await get_forecast(
            latitude=lat,
            longitude=lon,
            city=city,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to retrieve forecast: {exc}",
        )