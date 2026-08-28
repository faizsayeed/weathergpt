from fastapi import APIRouter
from pydantic import BaseModel

from app.services.ai_service import generate_ai_response


router = APIRouter(
    prefix="/api/chat",
    tags=["Chat"],
)


class ChatRequest(BaseModel):
    message: str
    conversation: list[dict] | None = None


@router.post("")
async def chat(request: ChatRequest):

    message = request.message.strip()

    if not message:
        return {
            "message": "",
            "response": "Please enter a question.",
            "location": None,
            "weather": None,
            "forecast": None,
            "source": "WeatherGPT",
        }

    result = await generate_ai_response(
        message=message,
        conversation=request.conversation,
    )

    return {
        "message": message,
        "response": result["response"],
        "location": result["location"],
        "weather": result["weather"],
        "forecast": result["forecast"],
        "source": "WeatherGPT",
    }