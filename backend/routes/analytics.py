"""
Analytics routes: daily summaries, weekly trends, wearable sync.
"""
import logging
from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.nutrition import DailyGoal, WearableSync
from models.user import User
from routes.auth import get_current_user
from services.nutrition_service import get_or_create_daily_goal

router = APIRouter()
logger = logging.getLogger(__name__)


# ── Schemas ───────────────────────────────────────────────────────────────────

class DailySummaryOut(BaseModel):
    goal_date: date
    calorie_target: float
    calorie_actual: float
    protein_target_g: float
    protein_actual_g: float
    carbs_target_g: float
    carbs_actual_g: float
    fat_target_g: float
    fat_actual_g: float
    water_target_ml: float
    water_actual_ml: float

    @property
    def calorie_remaining(self) -> float:
        return max(0, self.calorie_target - self.calorie_actual)

    model_config = {"from_attributes": True}


class WearableSyncRequest(BaseModel):
    source: str = "manual"
    sync_date: date
    steps: int | None = None
    calories_burned: float | None = None
    active_minutes: int | None = None
    heart_rate_avg: float | None = None
    sleep_hours: float | None = None


class WearableSyncOut(WearableSyncRequest):
    id: int
    model_config = {"from_attributes": True}


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/today", response_model=DailySummaryOut)
async def get_today_summary(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Return today's nutrition goal vs actual summary."""
    daily_goal = await get_or_create_daily_goal(db, current_user, date.today())
    return daily_goal


@router.get("/daily/{on_date}", response_model=DailySummaryOut)
async def get_daily_summary(
    on_date: date,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Return nutrition summary for a specific date."""
    daily_goal = await get_or_create_daily_goal(db, current_user, on_date)
    return daily_goal


@router.get("/weekly", response_model=list[DailySummaryOut])
async def get_weekly_summary(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Return last 7 days of nutrition summaries."""
    today = date.today()
    summaries = []
    for i in range(7):
        d = today - timedelta(days=i)
        goal = await get_or_create_daily_goal(db, current_user, d)
        summaries.append(goal)
    return summaries


@router.post("/wearable", response_model=WearableSyncOut, status_code=201)
async def sync_wearable(
    body: WearableSyncRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Ingest wearable activity data.
    In production, this would be called by the Fitbit/Apple Health webhook adapter.
    """
    # Upsert: replace existing sync for same user+date+source
    existing = await db.execute(
        select(WearableSync).where(
            WearableSync.user_id == current_user.id,
            WearableSync.sync_date == body.sync_date,
            WearableSync.source == body.source,
        )
    )
    sync = existing.scalar_one_or_none()

    if sync:
        sync.steps = body.steps
        sync.calories_burned = body.calories_burned
        sync.active_minutes = body.active_minutes
        sync.heart_rate_avg = body.heart_rate_avg
        sync.sleep_hours = body.sleep_hours
    else:
        sync = WearableSync(
            user_id=current_user.id,
            **body.model_dump(),
        )
        db.add(sync)

    await db.flush()

    # Recalculate daily goal with updated calorie burn
    await get_or_create_daily_goal(db, current_user, body.sync_date)

    return sync
