"""
AI service: food photo analysis via OpenAI Vision + AI coaching chat.
Falls back to mock data when OPENAI_API_KEY is not configured (dev mode).
"""
import base64
import json
import logging
from pathlib import Path
from typing import Optional

from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


# ── Data classes (simple dicts for now — could be Pydantic models) ────────────

MOCK_FOOD_ANALYSIS = {
    "foods": [
        {"name": "Grilled Chicken Breast", "quantity": 150, "unit": "g",
         "calories": 248, "protein_g": 46.5, "carbs_g": 0, "fat_g": 5.4,
         "fiber_g": 0, "sugar_g": 0},
        {"name": "Brown Rice", "quantity": 180, "unit": "g",
         "calories": 216, "protein_g": 5.0, "carbs_g": 44.0, "fat_g": 1.8,
         "fiber_g": 3.5, "sugar_g": 0.7},
        {"name": "Steamed Broccoli", "quantity": 100, "unit": "g",
         "calories": 34, "protein_g": 2.8, "carbs_g": 6.6, "fat_g": 0.4,
         "fiber_g": 2.6, "sugar_g": 1.7},
    ],
    "confidence": 0.85,
    "notes": "Mock analysis — set OPENAI_API_KEY for real vision analysis.",
}


async def analyze_food_photo(image_path: str) -> dict:
    """
    Analyze a food photo and return structured nutrition data.

    Args:
        image_path: Local filesystem path to the uploaded image.
    Returns:
        dict with 'foods' list, 'confidence', and 'notes'.
    """
    if not settings.openai_api_key:
        logger.warning("OPENAI_API_KEY not set — returning mock food analysis.")
        return MOCK_FOOD_ANALYSIS

    try:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=settings.openai_api_key)

        # Read and base64-encode the image
        image_bytes = Path(image_path).read_bytes()
        b64_image = base64.b64encode(image_bytes).decode()

        # Determine MIME type from extension
        ext = Path(image_path).suffix.lower()
        mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png",
                "webp": "image/webp"}.get(ext.lstrip("."), "image/jpeg")

        prompt = """Analyze this food photo. For each identifiable food item, return a JSON object with:
{
  "foods": [
    {
      "name": "food name",
      "quantity": <number>,
      "unit": "g|ml|cup|piece|serving",
      "calories": <kcal>,
      "protein_g": <grams>,
      "carbs_g": <grams>,
      "fat_g": <grams>,
      "fiber_g": <grams>,
      "sugar_g": <grams>
    }
  ],
  "confidence": <0.0-1.0>,
  "notes": "any relevant observations"
}
Be as accurate as possible with portion estimates. Return only valid JSON."""

        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url",
                         "image_url": {"url": f"data:{mime};base64,{b64_image}",
                                       "detail": "high"}},
                    ],
                }
            ],
            max_tokens=1024,
            temperature=0.2,
        )

        raw = response.choices[0].message.content.strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1].lstrip("json").strip()

        return json.loads(raw)

    except Exception as exc:
        logger.error("Food photo analysis failed: %s", exc)
        # Graceful fallback — return empty analysis with error note
        return {
            "foods": [],
            "confidence": 0.0,
            "notes": f"Analysis failed: {exc}. Please add food items manually.",
        }


async def get_coach_response(
    user_context: dict,
    conversation_history: list[dict],
    user_message: str,
) -> str:
    """
    Generate an AI nutrition coach response.

    Args:
        user_context: Dict with user profile + today's nutrition summary.
        conversation_history: Previous [{"role": ..., "content": ...}] messages.
        user_message: The user's current question.
    Returns:
        Coach reply as a plain string.
    """
    if not settings.openai_api_key:
        return (
            "I'm your AI nutrition coach! (Running in demo mode — set OPENAI_API_KEY "
            "to unlock real coaching.) Based on your data, you're on track for today. "
            "Keep it up! 💪"
        )

    try:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=settings.openai_api_key)

        system_prompt = f"""You are NutriPulse, a friendly and knowledgeable AI nutrition coach.
You help users achieve their health goals through evidence-based dietary guidance.
Be encouraging, specific, and actionable. Keep responses concise (2-4 sentences max unless a detailed explanation is needed).

User profile:
- Name: {user_context.get('name', 'User')}
- Goal: {user_context.get('goal', 'maintain')}
- Age: {user_context.get('age', 'unknown')}
- Weight: {user_context.get('weight_kg', 'unknown')} kg

Today's nutrition summary:
- Calories: {user_context.get('calories_consumed', 0)} / {user_context.get('calorie_target', 2000)} kcal
- Protein: {user_context.get('protein_g', 0)}g / {user_context.get('protein_target_g', 150)}g
- Carbs: {user_context.get('carbs_g', 0)}g / {user_context.get('carbs_target_g', 250)}g
- Fat: {user_context.get('fat_g', 0)}g / {user_context.get('fat_target_g', 65)}g

Always cite your reasoning briefly. Never give medical diagnoses."""

        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(conversation_history[-10:])  # keep last 10 turns for context
        messages.append({"role": "user", "content": user_message})

        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            max_tokens=512,
            temperature=0.7,
        )

        return response.choices[0].message.content.strip()

    except Exception as exc:
        logger.error("Coach response failed: %s", exc)
        return "I'm having trouble connecting right now. Please try again in a moment."
