"""
AI Coach routes: conversational nutrition coaching endpoint.
"""
import logging
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.user import User
from routes.auth import get_current_user
from services.ai_service import get_coach_response
from services.nutrition_service import get_or_create_daily_goal

router = APIRouter()
logger = logging.getLogger(__name__)


class ChatMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str


class CoachRequest(BaseModel):
    message: str
    history: list[ChatMessage] = []  # recent conversation turns for context


class CoachResponse(BaseModel):
    reply: str


@router.post("/chat", response_model=CoachResponse)
async def chat_with_coach(
    body: CoachRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Send a message to the AI nutrition coach.
    Provide conversation history for multi-turn context.
    """
    # Build user context from today's data
    daily_goal = await get_or_create_daily_goal(db, current_user, date.today())

    user_context = {
        "name": current_user.full_name,
        "goal": current_user.goal or "maintain",
        "age": current_user.age,
        "weight_kg": current_user.weight_kg,
        "calories_consumed": daily_goal.calorie_actual,
        "calorie_target": daily_goal.calorie_target,
        "protein_g": daily_goal.protein_actual_g,
        "protein_target_g": daily_goal.protein_target_g,
        "carbs_g": daily_goal.carbs_actual_g,
        "carbs_target_g": daily_goal.carbs_target_g,
        "fat_g": daily_goal.fat_actual_g,
        "fat_target_g": daily_goal.fat_target_g,
    }

    history = [{"role": m.role, "content": m.content} for m in body.history]

    reply = await get_coach_response(user_context, history, body.message)
    logger.info("Coach replied to user %s: %d chars", current_user.id, len(reply))

    return CoachResponse(reply=reply)
