import httpx


async def search_location(query: str):
    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": query,
        "count": 5,
        "language": "en",
        "format": "json",
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(
            url,
            params=params,
            timeout=10,
        )

    response.raise_for_status()

    data = response.json()

    results = data.get("results", [])

    return [
        {
            "name": result.get("name"),
            "latitude": result.get("latitude"),
            "longitude": result.get("longitude"),
            "country": result.get("country"),
            "state": result.get("admin1"),
            "timezone": result.get("timezone"),
        }
        for result in results
    ]