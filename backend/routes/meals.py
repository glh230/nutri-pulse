"""
Meal routes: CRUD + food photo upload + AI analysis.
"""
import json
import logging
import os
import uuid
from datetime import date, datetime
from typing import Annotated

import aiofiles
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.meal import Meal, MealItem
from models.user import User
from routes.auth import get_current_user
from services.ai_service import analyze_food_photo
from services.nutrition_service import get_or_create_daily_goal, refresh_daily_actuals

router = APIRouter()
logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


# ── Schemas ───────────────────────────────────────────────────────────────────

class MealItemOut(BaseModel):
    id: int
    food_name: str
    quantity: float
    unit: str
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: float
    sugar_g: float
    data_source: str
    model_config = {"from_attributes": True}


class MealOut(BaseModel):
    id: int
    name: str | None
    meal_type: str
    photo_url: str | None
    notes: str | None
    total_calories: float
    total_protein_g: float
    total_carbs_g: float
    total_fat_g: float
    total_fiber_g: float
    total_sugar_g: float
    eaten_at: datetime
    items: list[MealItemOut] = []
    model_config = {"from_attributes": True}


class ManualMealRequest(BaseModel):
    name: str | None = None
    meal_type: str = "snack"
    notes: str | None = None
    eaten_at: datetime | None = None
    items: list[dict]  # [{food_name, quantity, unit, calories, ...}]


# ── Helpers ───────────────────────────────────────────────────────────────────

def _sum_nutrition(items: list) -> dict:
    """Sum nutrition fields across a list of item dicts or MealItem ORM objects."""
    totals = {k: 0.0 for k in ("calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "sugar_g")}
    for item in items:
        for field in totals:
            totals[field] += getattr(item, field, 0) if hasattr(item, field) else item.get(field, 0)
    return totals


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post("/analyze-photo", status_code=200)
async def analyze_photo(
    current_user: Annotated[User, Depends(get_current_user)],
    file: UploadFile = File(...),
):
    """
    Upload a food photo and get AI-powered nutrition analysis.
    Does NOT save a meal — use POST /meals to persist.
    """
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Unsupported file type: {ext}. Allowed: {ALLOWED_EXTENSIONS}")

    # Stream to temp file to avoid holding large bytes in memory
    tmp_path = f"/tmp/nutripulse_{uuid.uuid4().hex}{ext}"
    try:
        content = await file.read()
        if len(content) > MAX_UPLOAD_BYTES:
            raise HTTPException(413, "File too large. Max 10 MB.")

        async with aiofiles.open(tmp_path, "wb") as f:
            await f.write(content)

        analysis = await analyze_food_photo(tmp_path)
        return {"analysis": analysis}

    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@router.post("/from-photo", response_model=MealOut, status_code=201)
async def create_meal_from_photo(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    meal_type: str = Form("snack"),
    notes: str = Form(""),
    file: UploadFile = File(...),
):
    """Upload a food photo, analyze it, and save the meal to the database."""
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Unsupported file type: {ext}")

    # Save permanently under uploads/
    filename = f"{uuid.uuid4().hex}{ext}"
    upload_path = f"uploads/{filename}"
    os.makedirs("uploads", exist_ok=True)

    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "File too large. Max 10 MB.")

    async with aiofiles.open(upload_path, "wb") as f:
        await f.write(content)

    # AI analysis
    analysis = await analyze_food_photo(upload_path)

    # Build meal + items
    meal = Meal(
        user_id=current_user.id,
        meal_type=meal_type,
        photo_url=f"/uploads/{filename}",
        notes=notes or None,
        ai_analysis=json.dumps(analysis),
    )

    items = []
    for food in analysis.get("foods", []):
        item = MealItem(
            food_name=food.get("name", "Unknown"),
            quantity=food.get("quantity", 1),
            unit=food.get("unit", "g"),
            calories=food.get("calories", 0),
            protein_g=food.get("protein_g", 0),
            carbs_g=food.get("carbs_g", 0),
            fat_g=food.get("fat_g", 0),
            fiber_g=food.get("fiber_g", 0),
            sugar_g=food.get("sugar_g", 0),
            data_source="ai_vision",
        )
        items.append(item)
        meal.items.append(item)

    # Set aggregate totals
    totals = _sum_nutrition(analysis.get("foods", []))
    meal.total_calories = totals["calories"]
    meal.total_protein_g = totals["protein_g"]
    meal.total_carbs_g = totals["carbs_g"]
    meal.total_fat_g = totals["fat_g"]
    meal.total_fiber_g = totals["fiber_g"]
    meal.total_sugar_g = totals["sugar_g"]

    db.add(meal)
    await db.flush()

    # Ensure daily goal exists and update actuals
    await get_or_create_daily_goal(db, current_user, date.today())
    await refresh_daily_actuals(db, current_user.id, date.today())

    return meal


@router.post("/", response_model=MealOut, status_code=201)
async def create_meal_manual(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    body: ManualMealRequest,
):
    """Create a meal with manually entered food items."""
    meal = Meal(
        user_id=current_user.id,
        meal_type=body.meal_type,
        notes=body.notes,
        eaten_at=body.eaten_at or datetime.utcnow(),
    )

    for item_data in body.items:
        item = MealItem(
            food_name=item_data.get("food_name", "Unknown"),
            quantity=item_data.get("quantity", 1),
            unit=item_data.get("unit", "serving"),
            calories=item_data.get("calories", 0),
            protein_g=item_data.get("protein_g", 0),
            carbs_g=item_data.get("carbs_g", 0),
            fat_g=item_data.get("fat_g", 0),
            fiber_g=item_data.get("fiber_g", 0),
            sugar_g=item_data.get("sugar_g", 0),
            data_source="manual",
        )
        meal.items.append(item)

    totals = _sum_nutrition(body.items)
    meal.total_calories = totals["calories"]
    meal.total_protein_g = totals["protein_g"]
    meal.total_carbs_g = totals["carbs_g"]
    meal.total_fat_g = totals["fat_g"]
    meal.total_fiber_g = totals["fiber_g"]
    meal.total_sugar_g = totals["sugar_g"]

    db.add(meal)
    await db.flush()

    await get_or_create_daily_goal(db, current_user, date.today())
    await refresh_daily_actuals(db, current_user.id, date.today())

    return meal


@router.get("/", response_model=list[MealOut])
async def list_meals(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    on_date: date | None = None,
    limit: int = 20,
    offset: int = 0,
):
    """List meals for the current user. Filter by date with ?on_date=YYYY-MM-DD."""
    query = select(Meal).where(Meal.user_id == current_user.id)
    if on_date:
        from sqlalchemy import func as sqlfunc
        query = query.where(sqlfunc.date(Meal.eaten_at) == on_date)
    query = query.order_by(Meal.eaten_at.desc()).limit(limit).offset(offset)

    result = await db.execute(query)
    return result.scalars().all()


@router.delete("/{meal_id}", status_code=204)
async def delete_meal(
    meal_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Delete a meal by ID (must belong to current user)."""
    result = await db.execute(
        select(Meal).where(Meal.id == meal_id, Meal.user_id == current_user.id)
    )
    meal = result.scalar_one_or_none()
    if not meal:
        raise HTTPException(status_code=404, detail="Meal not found.")

    eaten_date = meal.eaten_at.date()
    await db.delete(meal)
    await db.flush()
    await refresh_daily_actuals(db, current_user.id, eaten_date)
