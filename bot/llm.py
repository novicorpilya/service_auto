import os
import json
import logging
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

api_key = os.getenv("GEMINI_API_KEY", "")
# Используем новый SDK
client = genai.Client(api_key=api_key) if api_key and api_key != "your_gemini_api_key_here" else None

class CarSearchParams(BaseModel):
    make: str | None = Field(default=None, description="Марка автомобиля (на английском языке). Если не указано, верни null.")
    color: str | None = Field(default=None, description="ОБЯЗАТЕЛЬНО ПЕРЕВЕДИ ЦВЕТ НА АНГЛИЙСКИЙ ЯЗЫК (например: 'красный' -> 'Red').")
    price_max: float | None = Field(default=None, description="Максимальная цена. Обязательно конвертируй в полные числа (2 млн = 2000000).")
    year_min: int | None = Field(default=None, description="Минимальный год выпуска. Не придумывай его: если не указан явно, верни null.")

async def extract_search_params(user_query: str) -> dict:
    """Uses Gemini Structured Outputs to convert natural language to JSON filters"""
    if not client:
        logger.warning("No valid GEMINI_API_KEY provided. Returning empty params.")
        return {}

    try:
        # В новом SDK асинхронные методы находятся в client.aio
        response = await client.aio.models.generate_content(
            model="gemini-3-flash-preview",
            contents=user_query,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=CarSearchParams,
                temperature=0.0
            ),
        )
        
        args = json.loads(response.text)
        logger.info(f"Extracted parameters via Gemini: {args}")
        return args
    except Exception as e:
        logger.error(f"Error during Gemini parameter extraction: {e}")
        return {}
