import time
from typing import Any

import httpx


OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

# Simple in-memory cache.
# key -> {"timestamp": ..., "data": ...}
_weather_cache: dict[str, dict[str, Any]] = {}

CACHE_SECONDS = 300


# Demo fallback data.
# These are clearly demo values and are used only when live weather
# data cannot be obtained.
DEMO_WEATHER = {
    "Hyderabad": {
        "latitude": 17.3850,
        "longitude": 78.4867,
        "temperature": 29,
        "feels_like": 31,
        "humidity": 68,
        "wind_speed": 12,
        "wind_direction": 220,
        "pressure": 1008,
        "visibility": 10,
        "uv_index": 6,
        "weather_code": 2,
        "condition": "Partly Cloudy",
        "rain_probability": 35,
    },
    "Delhi": {
        "latitude": 28.6139,
        "longitude": 77.2090,
        "temperature": 32,
        "feels_like": 34,
        "humidity": 55,
        "wind_speed": 10,
        "wind_direction": 180,
        "pressure": 1005,
        "visibility": 8,
        "uv_index": 7,
        "weather_code": 1,
        "condition": "Mainly Clear",
        "rain_probability": 20,
    },
    "Mumbai": {
        "latitude": 19.0760,
        "longitude": 72.8777,
        "temperature": 28,
        "feels_like": 31,
        "humidity": 78,
        "wind_speed": 15,
        "wind_direction": 240,
        "pressure": 1007,
        "visibility": 7,
        "uv_index": 5,
        "weather_code": 3,
        "condition": "Cloudy",
        "rain_probability": 55,
    },
    "Bengaluru": {
        "latitude": 12.9716,
        "longitude": 77.5946,
        "temperature": 24,
        "feels_like": 25,
        "humidity": 72,
        "wind_speed": 9,
        "wind_direction": 210,
        "pressure": 1012,
        "visibility": 9,
        "uv_index": 5,
        "weather_code": 2,
        "condition": "Partly Cloudy",
        "rain_probability": 45,
    },
    "Chennai": {
        "latitude": 13.0827,
        "longitude": 80.2707,
        "temperature": 31,
        "feels_like": 35,
        "humidity": 74,
        "wind_speed": 17,
        "wind_direction": 160,
        "pressure": 1006,
        "visibility": 8,
        "uv_index": 7,
        "weather_code": 2,
        "condition": "Partly Cloudy",
        "rain_probability": 40,
    },
    "Vijayawada": {
        "latitude": 16.5062,
        "longitude": 80.6480,
        "temperature": 30,
        "feels_like": 34,
        "humidity": 70,
        "wind_speed": 13,
        "wind_direction": 190,
        "pressure": 1008,
        "visibility": 9,
        "uv_index": 7,
        "weather_code": 1,
        "condition": "Mainly Clear",
        "rain_probability": 30,
    },
    "Kolkata": {
        "latitude": 22.5726,
        "longitude": 88.3639,
        "temperature": 30,
        "feels_like": 35,
        "humidity": 80,
        "wind_speed": 11,
        "wind_direction": 150,
        "pressure": 1004,
        "visibility": 7,
        "uv_index": 6,
        "weather_code": 3,
        "condition": "Cloudy",
        "rain_probability": 60,
    },
    "Ahmedabad": {
        "latitude": 23.0225,
        "longitude": 72.5714,
        "temperature": 35,
        "feels_like": 37,
        "humidity": 48,
        "wind_speed": 14,
        "wind_direction": 210,
        "pressure": 1003,
        "visibility": 10,
        "uv_index": 8,
        "weather_code": 1,
        "condition": "Mainly Clear",
        "rain_probability": 15,
    },
}


def weather_condition(code: int | None) -> str:
    """Convert Open-Meteo weather code into a readable condition."""

    if code is None:
        return "Unknown"

    conditions = {
        0: "Clear Sky",
        1: "Mainly Clear",
        2: "Partly Cloudy",
        3: "Cloudy",
        45: "Fog",
        48: "Rime Fog",
        51: "Light Drizzle",
        53: "Moderate Drizzle",
        55: "Dense Drizzle",
        61: "Slight Rain",
        63: "Moderate Rain",
        65: "Heavy Rain",
        71: "Slight Snow",
        73: "Moderate Snow",
        75: "Heavy Snow",
        80: "Slight Rain Showers",
        81: "Moderate Rain Showers",
        82: "Violent Rain Showers",
        95: "Thunderstorm",
        96: "Thunderstorm with Hail",
        99: "Thunderstorm with Heavy Hail",
    }

    return conditions.get(code, "Unknown")


def _cache_get(key: str) -> Any | None:
    cached = _weather_cache.get(key)

    if not cached:
        return None

    age = time.time() - cached["timestamp"]

    if age > CACHE_SECONDS:
        _weather_cache.pop(key, None)
        return None

    return cached["data"]


def _cache_set(key: str, data: Any) -> None:
    _weather_cache[key] = {
        "timestamp": time.time(),
        "data": data,
    }


async def get_current_weather(
    latitude: float,
    longitude: float,
    city: str | None = None,
) -> dict[str, Any]:

    cache_key = f"current:{round(latitude, 3)}:{round(longitude, 3)}"

    cached = _cache_get(cache_key)

    if cached:
        return cached

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "weather_code,"
            "wind_speed_10m,"
            "wind_direction_10m,"
            "surface_pressure"
        ),
        "hourly": (
            "visibility,"
            "uv_index,"
            "precipitation_probability"
        ),
        "forecast_days": 1,
        "timezone": "auto",
    }

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(
                OPEN_METEO_URL,
                params=params,
            )

            response.raise_for_status()
            data = response.json()

        current = data.get("current", {})
        hourly = data.get("hourly", {})

        visibility = hourly.get("visibility", [None])[0]
        uv_index = hourly.get("uv_index", [None])[0]
        rain_probability = hourly.get(
            "precipitation_probability",
            [None],
        )[0]

        result = {
            "location": city or "Selected Location",
            "latitude": latitude,
            "longitude": longitude,
            "temperature": current.get("temperature_2m"),
            "feels_like": current.get("apparent_temperature"),
            "humidity": current.get("relative_humidity_2m"),
            "weather_code": current.get("weather_code"),
            "condition": weather_condition(
                current.get("weather_code")
            ),
            "wind_speed": current.get("wind_speed_10m"),
            "wind_direction": current.get("wind_direction_10m"),
            "pressure": current.get("surface_pressure"),
            "visibility": (
                visibility / 1000
                if visibility is not None
                else None
            ),
            "uv_index": uv_index,
            "rain_probability": rain_probability,
            "source": "Open-Meteo",
            "demo_data": False,
        }

        _cache_set(cache_key, result)

        return result

    except Exception:
        fallback = _find_demo_location(
            latitude,
            longitude,
            city,
        )

        return {
            **fallback,
            "source": "Demo fallback",
            "demo_data": True,
        }


def _find_demo_location(
    latitude: float,
    longitude: float,
    city: str | None = None,
) -> dict[str, Any]:

    if city:
        city_lower = city.lower()

        for name, data in DEMO_WEATHER.items():
            if name.lower() == city_lower:
                return {
                    "location": name,
                    **data,
                }

    nearest_city = min(
        DEMO_WEATHER.items(),
        key=lambda item: (
            (item[1]["latitude"] - latitude) ** 2
            + (item[1]["longitude"] - longitude) ** 2
        ),
    )

    name, data = nearest_city

    return {
        "location": name,
        **data,
    }


async def get_forecast(
    latitude: float,
    longitude: float,
    city: str | None = None,
) -> dict[str, Any]:

    cache_key = f"forecast:{round(latitude, 3)}:{round(longitude, 3)}"

    cached = _cache_get(cache_key)

    if cached:
        return cached

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": (
            "temperature_2m,"
            "apparent_temperature,"
            "precipitation_probability,"
            "weather_code,"
            "wind_speed_10m,"
            "relative_humidity_2m"
        ),
        "daily": (
            "weather_code,"
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_probability_max,"
            "precipitation_sum,"
            "wind_speed_10m_max,"
            "uv_index_max"
        ),
        "forecast_days": 7,
        "timezone": "auto",
    }

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(
                OPEN_METEO_URL,
                params=params,
            )

            response.raise_for_status()
            data = response.json()

        hourly = data.get("hourly", {})
        daily = data.get("daily", {})

        hourly_forecast = []

        times = hourly.get("time", [])

        for index, timestamp in enumerate(times[:24]):
            hourly_forecast.append(
                {
                    "time": timestamp,
                    "temperature": _get_value(
                        hourly.get("temperature_2m"),
                        index,
                    ),
                    "feels_like": _get_value(
                        hourly.get("apparent_temperature"),
                        index,
                    ),
                    "rain_probability": _get_value(
                        hourly.get(
                            "precipitation_probability"
                        ),
                        index,
                    ),
                    "weather_code": _get_value(
                        hourly.get("weather_code"),
                        index,
                    ),
                    "condition": weather_condition(
                        _get_value(
                            hourly.get("weather_code"),
                            index,
                        )
                    ),
                    "wind_speed": _get_value(
                        hourly.get("wind_speed_10m"),
                        index,
                    ),
                    "humidity": _get_value(
                        hourly.get(
                            "relative_humidity_2m"
                        ),
                        index,
                    ),
                }
            )

        daily_forecast = []

        daily_times = daily.get("time", [])

        for index, date in enumerate(daily_times):
            daily_forecast.append(
                {
                    "date": date,
                    "temperature_max": _get_value(
                        daily.get("temperature_2m_max"),
                        index,
                    ),
                    "temperature_min": _get_value(
                        daily.get("temperature_2m_min"),
                        index,
                    ),
                    "rain_probability": _get_value(
                        daily.get(
                            "precipitation_probability_max"
                        ),
                        index,
                    ),
                    "rainfall": _get_value(
                        daily.get("precipitation_sum"),
                        index,
                    ),
                    "wind_speed_max": _get_value(
                        daily.get("wind_speed_10m_max"),
                        index,
                    ),
                    "uv_index": _get_value(
                        daily.get("uv_index_max"),
                        index,
                    ),
                    "weather_code": _get_value(
                        daily.get("weather_code"),
                        index,
                    ),
                    "condition": weather_condition(
                        _get_value(
                            daily.get("weather_code"),
                            index,
                        )
                    ),
                }
            )

        result = {
            "location": city or "Selected Location",
            "latitude": latitude,
            "longitude": longitude,
            "hourly": hourly_forecast,
            "daily": daily_forecast,
            "source": "Open-Meteo",
            "demo_data": False,
        }

        _cache_set(cache_key, result)

        return result

    except Exception:
        return _demo_forecast(city)


def _get_value(values: list[Any] | None, index: int) -> Any:
    if not values:
        return None

    if index >= len(values):
        return None

    return values[index]


def _demo_forecast(city: str | None = None) -> dict[str, Any]:

    location = city or "Hyderabad"

    base = _find_demo_location(
        DEMO_WEATHER["Hyderabad"]["latitude"],
        DEMO_WEATHER["Hyderabad"]["longitude"],
        city,
    )

    hourly = []

    for hour in range(24):
        hourly.append(
            {
                "time": f"Demo Hour {hour + 1}",
                "temperature": base["temperature"],
                "feels_like": base["feels_like"],
                "rain_probability": base["rain_probability"],
                "weather_code": base["weather_code"],
                "condition": base["condition"],
                "wind_speed": base["wind_speed"],
                "humidity": base["humidity"],
            }
        )

    daily = []

    for day in range(7):
        daily.append(
            {
                "date": f"Demo Day {day + 1}",
                "temperature_max": base["temperature"] + 2,
                "temperature_min": base["temperature"] - 4,
                "rain_probability": base["rain_probability"],
                "rainfall": 0,
                "wind_speed_max": base["wind_speed"] + 4,
                "uv_index": base["uv_index"],
                "weather_code": base["weather_code"],
                "condition": base["condition"],
            }
        )

    return {
        "location": location,
        "latitude": base["latitude"],
        "longitude": base["longitude"],
        "hourly": hourly,
        "daily": daily,
        "source": "Demo fallback",
        "demo_data": True,
    }