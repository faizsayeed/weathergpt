import json

from groq import AsyncGroq

from app.config import settings
from app.services.ai_tools import execute_tool


client = AsyncGroq(
    api_key=settings.groq_api_key
)


SYSTEM_PROMPT = """
You are WeatherGPT, an intelligent conversational weather assistant.

You answer users naturally and intelligently using real weather
data when necessary.

AVAILABLE TOOLS:

1. search_location
   Find coordinates for a city or place.

2. get_current_weather
   Get current weather conditions.

3. get_forecast
   Get the 7-day forecast.

IMPORTANT RULES:

- Never invent current or forecast weather data.
- Use get_current_weather for current weather questions.
- Use get_forecast for future weather questions.
- If a location is unknown, use search_location first.
- For activities such as cycling, walking, running, driving,
  travelling, picnics and outdoor events, use relevant weather
  data and explain your reasoning.
- General weather/science questions can be answered without
  calling weather tools.
- Never dump raw JSON to the user.
- Give a natural conversational answer.
- Understand follow-up questions using conversation history.
- Distinguish current weather from forecast weather.
- Never claim future weather is certain.
"""


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_location",
            "description": (
                "Search for a city, town, or place and return "
                "its geographic coordinates."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "City or place name.",
                    }
                },
                "required": ["query"],
            },
        },
    },

    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": (
                "Get current weather conditions for a specific "
                "location."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                    },
                    "latitude": {
                        "type": "number",
                    },
                    "longitude": {
                        "type": "number",
                    },
                },
                "required": [
                    "city",
                    "latitude",
                    "longitude",
                ],
            },
        },
    },

    {
        "type": "function",
        "function": {
            "name": "get_forecast",
            "description": (
                "Get the 7-day weather forecast for a "
                "specific location."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                    },
                    "latitude": {
                        "type": "number",
                    },
                    "longitude": {
                        "type": "number",
                    },
                },
                "required": [
                    "city",
                    "latitude",
                    "longitude",
                ],
            },
        },
    },
]


async def generate_ai_response(
    message: str,
    conversation: list[dict] | None = None,
) -> dict:

    if conversation is None:
        conversation = []

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        }
    ]

    messages.extend(conversation)

    messages.append(
        {
            "role": "user",
            "content": message,
        }
    )

    location = None
    weather = None
    forecast = None

    max_iterations = 8

    for _ in range(max_iterations):

        response = await client.chat.completions.create(
            model=settings.groq_model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )

        assistant_message = response.choices[0].message

        messages.append(
            assistant_message
        )

        tool_calls = assistant_message.tool_calls

        if not tool_calls:

            return {
                "response": assistant_message.content or "",
                "location": location,
                "weather": weather,
                "forecast": forecast,
            }

        for tool_call in tool_calls:

            function_name = (
                tool_call.function.name
            )

            try:

                arguments = json.loads(
                    tool_call.function.arguments
                )

                result = await execute_tool(
                    function_name,
                    arguments,
                )

                # Save important tool results
                if function_name == "search_location":

                    if result:
                        first = result[0]

                        location = {
                            "city": first.get("name"),
                            "latitude": first.get("latitude"),
                            "longitude": first.get("longitude"),
                            "country": first.get("country"),
                            "state": first.get("state"),
                            "timezone": first.get("timezone"),
                        }

                elif function_name == "get_current_weather":

                    weather = result

                    location = {
                        "city": result.get(
                            "location"
                        ),
                        "latitude": result.get(
                            "latitude"
                        ),
                        "longitude": result.get(
                            "longitude"
                        ),
                    }

                elif function_name == "get_forecast":

                    forecast = result

                    location = {
                        "city": result.get(
                            "location"
                        ),
                        "latitude": result.get(
                            "latitude"
                        ),
                        "longitude": result.get(
                            "longitude"
                        ),
                    }

                tool_output = json.dumps(
                    result,
                    ensure_ascii=False,
                    default=str,
                )

            except Exception as error:

                tool_output = json.dumps(
                    {
                        "error": str(error)
                    }
                )

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": function_name,
                    "content": tool_output,
                }
            )

    return {
        "response": (
            "I was unable to complete the weather "
            "analysis."
        ),
        "location": location,
        "weather": weather,
        "forecast": forecast,
    }