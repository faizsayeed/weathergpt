from fastapi import APIRouter, Query
import httpx


router = APIRouter(
    prefix="/api/locations",
    tags=["Locations"],
)


@router.get("/search")
async def search_locations(
    q: str = Query(..., min_length=2),
):
    geocoding_url = (
        "https://geocoding-api.open-meteo.com/v1/search"
    )

    params = {
        "name": q,
        "count": 8,
        "language": "en",
        "format": "json",
    }

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(
                geocoding_url,
                params=params,
            )

            response.raise_for_status()

        data = response.json()

        results = []

        for item in data.get("results", []):
            results.append(
                {
                    "name": item.get("name"),
                    "latitude": item.get("latitude"),
                    "longitude": item.get("longitude"),
                    "country": item.get("country"),
                    "country_code": item.get("country_code"),
                    "state": item.get("admin1"),
                    "timezone": item.get("timezone"),
                }
            )

        return {
            "query": q,
            "results": results,
            "count": len(results),
        }

    except httpx.HTTPError:
        return {
            "query": q,
            "results": [],
            "count": 0,
            "message": "Location service unavailable",
        }

    except Exception as exc:
        return {
            "query": q,
            "results": [],
            "count": 0,
            "message": f"Location search failed: {str(exc)}",
        }