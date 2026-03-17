"""
Nutrition service: TDEE calculation, daily summary aggregation, goal management.
"""
import logging
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.meal import Meal
from models.nutrition import DailyGoal, WearableSync
from models.user import User

logger = logging.getLogger(__name__)

# ── TDEE / calorie target helpers ─────────────────────────────────────────────

ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very_active": 1.9,
}

GOAL_ADJUSTMENTS = {
    "lose_weight": -500,   # 0.5 kg/week deficit
    "maintain": 0,
    "gain_muscle": +300,   # lean bulk surplus
    "custom": 0,
}


def calculate_tdee(user: User, calories_burned_extra: float = 0) -> float:
    """
    Estimate Total Daily Energy Expenditure using Mifflin-St Jeor.

    Args:
        user: User ORM instance with age, weight_kg, height_cm.
        calories_burned_extra: Additional calories from wearable data.
    Returns:
        Estimated TDEE in kcal.
    """
    if not all([user.weight_kg, user.height_cm, user.age]):
        return 2000.0  # sensible default

    # Mifflin-St Jeor BMR (assumes male; extend with gender field as needed)
    bmr = 10 * user.weight_kg + 6.25 * user.height_cm - 5 * user.age + 5
    multiplier = ACTIVITY_MULTIPLIERS.get(user.activity_level or "moderate", 1.55)
    tdee = bmr * multiplier + calories_burned_extra

    adjustment = GOAL_ADJUSTMENTS.get(user.goal or "maintain", 0)
    return max(1200, tdee + adjustment)  # never below 1200 kcal


def calculate_macro_targets(calorie_target: float, goal: str) -> dict:
    """
    Return macro targets (g) based on calorie target and user goal.
    Uses standard splits: 30/40/30 P/C/F for muscle gain, 25/45/30 for maintain.
    """
    splits = {
        "lose_weight":  {"protein": 0.35, "carbs": 0.40, "fat": 0.25},
        "gain_muscle":  {"protein": 0.30, "carbs": 0.45, "fat": 0.25},
        "maintain":     {"protein": 0.25, "carbs": 0.50, "fat": 0.25},
        "custom":       {"protein": 0.25, "carbs": 0.50, "fat": 0.25},
    }
    s = splits.get(goal, splits["maintain"])
    return {
        "protein_g": round(calorie_target * s["protein"] / 4, 1),  # 4 kcal/g
        "carbs_g":   round(calorie_target * s["carbs"] / 4, 1),
        "fat_g":     round(calorie_target * s["fat"] / 9, 1),      # 9 kcal/g
    }


# ── Daily summary ─────────────────────────────────────────────────────────────

async def get_or_create_daily_goal(
    db: AsyncSession, user: User, target_date: date
) -> DailyGoal:
    """
    Fetch the DailyGoal for a user on a given date, creating it if missing.
    Pulls wearable data to adjust calorie target if available.
    """
    result = await db.execute(
        select(DailyGoal).where(
            DailyGoal.user_id == user.id,
            DailyGoal.goal_date == target_date,
        )
    )
    daily_goal = result.scalar_one_or_none()

    if daily_goal:
        return daily_goal

    # Check for wearable calories burned today
    wearable_result = await db.execute(
        select(WearableSync).where(
            WearableSync.user_id == user.id,
            WearableSync.sync_date == target_date,
        ).order_by(WearableSync.synced_at.desc()).limit(1)
    )
    wearable = wearable_result.scalar_one_or_none()
    extra_burn = (wearable.calories_burned or 0) if wearable else 0

    calorie_target = calculate_tdee(user, extra_burn)
    macros = calculate_macro_targets(calorie_target, user.goal or "maintain")

    daily_goal = DailyGoal(
        user_id=user.id,
        goal_date=target_date,
        calorie_target=round(calorie_target, 0),
        **{k: round(v, 1) for k, v in macros.items()},
    )
    db.add(daily_goal)
    await db.flush()
    return daily_goal


async def refresh_daily_actuals(
    db: AsyncSession, user_id: int, target_date: date
) -> DailyGoal | None:
    """
    Re-aggregate today's consumed nutrition from meals and update DailyGoal.actuals.
    Called after any meal is added/updated/deleted.
    """
    # Aggregate from meals
    agg = await db.execute(
        select(
            func.coalesce(func.sum(Meal.total_calories), 0.0).label("cal"),
            func.coalesce(func.sum(Meal.total_protein_g), 0.0).label("prot"),
            func.coalesce(func.sum(Meal.total_carbs_g), 0.0).label("carbs"),
            func.coalesce(func.sum(Meal.total_fat_g), 0.0).label("fat"),
        ).where(
            Meal.user_id == user_id,
            func.date(Meal.eaten_at) == target_date,
        )
    )
    row = agg.one()

    goal_result = await db.execute(
        select(DailyGoal).where(
            DailyGoal.user_id == user_id,
            DailyGoal.goal_date == target_date,
        )
    )
    daily_goal = goal_result.scalar_one_or_none()
    if not daily_goal:
        return None

    daily_goal.calorie_actual = row.cal
    daily_goal.protein_actual_g = row.prot
    daily_goal.carbs_actual_g = row.carbs
    daily_goal.fat_actual_g = row.fat
    await db.flush()
    return daily_goal
