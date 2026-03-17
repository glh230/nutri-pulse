"""Meal and MealItem ORM models."""
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Meal(Base):
    __tablename__ = "meals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)

    # Meal metadata
    name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    # meal_type: breakfast, lunch, dinner, snack
    meal_type: Mapped[str] = mapped_column(String(50), default="snack")
    photo_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # AI analysis result (raw JSON stored as text for portability)
    ai_analysis: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Aggregate nutrition (computed from meal items)
    total_calories: Mapped[float] = mapped_column(Float, default=0.0)
    total_protein_g: Mapped[float] = mapped_column(Float, default=0.0)
    total_carbs_g: Mapped[float] = mapped_column(Float, default=0.0)
    total_fat_g: Mapped[float] = mapped_column(Float, default=0.0)
    total_fiber_g: Mapped[float] = mapped_column(Float, default=0.0)
    total_sugar_g: Mapped[float] = mapped_column(Float, default=0.0)

    eaten_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="meals")
    items: Mapped[list["MealItem"]] = relationship("MealItem", back_populates="meal", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Meal id={self.id} user_id={self.user_id} type={self.meal_type!r}>"


class MealItem(Base):
    """Individual food items within a meal (e.g. '1 cup brown rice')."""
    __tablename__ = "meal_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    meal_id: Mapped[int] = mapped_column(ForeignKey("meals.id", ondelete="CASCADE"), index=True)

    food_name: Mapped[str] = mapped_column(String(255), nullable=False)
    quantity: Mapped[float] = mapped_column(Float, default=1.0)
    unit: Mapped[str] = mapped_column(String(50), default="serving")

    # Per-item nutrition
    calories: Mapped[float] = mapped_column(Float, default=0.0)
    protein_g: Mapped[float] = mapped_column(Float, default=0.0)
    carbs_g: Mapped[float] = mapped_column(Float, default=0.0)
    fat_g: Mapped[float] = mapped_column(Float, default=0.0)
    fiber_g: Mapped[float] = mapped_column(Float, default=0.0)
    sugar_g: Mapped[float] = mapped_column(Float, default=0.0)

    # Source of nutrition data: ai_vision, nutritionix, usda, manual
    data_source: Mapped[str] = mapped_column(String(50), default="ai_vision")

    meal: Mapped["Meal"] = relationship("Meal", back_populates="items")

    def __repr__(self) -> str:
        return f"<MealItem {self.food_name!r} {self.quantity}{self.unit}>"
