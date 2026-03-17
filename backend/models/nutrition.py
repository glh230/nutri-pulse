"""DailyGoal and WearableSync ORM models."""
from datetime import date, datetime
from typing import Optional

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class DailyGoal(Base):
    """Per-user daily nutrition targets (calories, macros)."""
    __tablename__ = "daily_goals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)

    # Targets (AI-computed or user-set)
    calorie_target: Mapped[float] = mapped_column(Float, default=2000.0)
    protein_target_g: Mapped[float] = mapped_column(Float, default=150.0)
    carbs_target_g: Mapped[float] = mapped_column(Float, default=250.0)
    fat_target_g: Mapped[float] = mapped_column(Float, default=65.0)
    water_target_ml: Mapped[float] = mapped_column(Float, default=2500.0)

    # Actuals for the day (aggregated from meals)
    calorie_actual: Mapped[float] = mapped_column(Float, default=0.0)
    protein_actual_g: Mapped[float] = mapped_column(Float, default=0.0)
    carbs_actual_g: Mapped[float] = mapped_column(Float, default=0.0)
    fat_actual_g: Mapped[float] = mapped_column(Float, default=0.0)
    water_actual_ml: Mapped[float] = mapped_column(Float, default=0.0)

    goal_date: Mapped[date] = mapped_column(Date, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    user: Mapped["User"] = relationship("User", back_populates="daily_goals")


class WearableSync(Base):
    """Wearable device activity data (steps, calories burned, heart rate)."""
    __tablename__ = "wearable_syncs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)

    # Source: apple_health, fitbit, garmin, manual
    source: Mapped[str] = mapped_column(String(50), default="manual")
    sync_date: Mapped[date] = mapped_column(Date, nullable=False)

    steps: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    calories_burned: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    active_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    heart_rate_avg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    sleep_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    synced_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
