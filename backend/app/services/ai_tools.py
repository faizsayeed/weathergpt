import json

from app.services.location_tools import search_location
from app.services.weather_service import (
    get_current_weather,
    get_forecast,
)


async def execute_tool(
    name: str,
    arguments: dict,
):
    if name == "search_location":
        return await search_location(
            arguments["query"]
        )

    if name == "get_current_weather":
        return await get_current_weather(
            latitude=arguments["latitude"],
            longitude=arguments["longitude"],
            city=arguments.get("city"),
        )

    if name == "get_forecast":
        return await get_forecast(
            latitude=arguments["latitude"],
            longitude=arguments["longitude"],
            city=arguments.get("city"),
        )

    raise ValueError(
        f"Unknown tool: {name}"
    )


def tool_result_to_json(result):
    return json.dumps(
        result,
        ensure_ascii=False,
        default=str,
    )