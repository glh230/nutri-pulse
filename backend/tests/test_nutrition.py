"""Tests for nutrition service utilities."""
import pytest
from unittest.mock import MagicMock

from services.nutrition_service import calculate_tdee, calculate_macro_targets


def make_user(weight_kg=75, height_cm=175, age=30, goal="maintain", activity="moderate"):
    u = MagicMock()
    u.weight_kg = weight_kg
    u.height_cm = height_cm
    u.age = age
    u.goal = goal
    u.activity_level = activity
    return u


def test_tdee_moderate_maintenance():
    user = make_user()
    tdee = calculate_tdee(user)
    # Mifflin-St Jeor: 10*75 + 6.25*175 - 5*30 + 5 = 750+1093.75-150+5 = 1698.75 * 1.55 ≈ 2633
    assert 2400 < tdee < 2900


def test_tdee_weight_loss_deficit():
    user = make_user(goal="lose_weight")
    tdee_maintain = calculate_tdee(make_user(goal="maintain"))
    tdee_loss = calculate_tdee(user)
    assert tdee_loss == tdee_maintain - 500


def test_tdee_muscle_gain_surplus():
    user = make_user(goal="gain_muscle")
    tdee_maintain = calculate_tdee(make_user(goal="maintain"))
    tdee_gain = calculate_tdee(user)
    assert tdee_gain == tdee_maintain + 300


def test_tdee_minimum_calories():
    # Very low weight should never go below 1200
    user = make_user(weight_kg=20, height_cm=100, age=99, goal="lose_weight")
    tdee = calculate_tdee(user)
    assert tdee >= 1200


def test_tdee_with_extra_burn():
    user = make_user()
    tdee_base = calculate_tdee(user, calories_burned_extra=0)
    tdee_active = calculate_tdee(user, calories_burned_extra=500)
    assert tdee_active == tdee_base + 500


def test_tdee_missing_profile():
    u = MagicMock()
    u.weight_kg = None
    u.height_cm = None
    u.age = None
    u.goal = "maintain"
    u.activity_level = "moderate"
    assert calculate_tdee(u) == 2000.0


def test_macro_targets_protein_calories():
    macros = calculate_macro_targets(2000, "maintain")
    # 25% protein * 2000 = 500 kcal / 4 = 125g
    assert macros["protein_g"] == 125.0


def test_macro_targets_gain_muscle_high_carbs():
    macros = calculate_macro_targets(2500, "gain_muscle")
    # 45% carbs * 2500 = 1125 kcal / 4 = 281.25g
    assert macros["carbs_g"] == 281.2


def test_macro_targets_fat_grams():
    macros = calculate_macro_targets(2000, "maintain")
    # 25% fat * 2000 = 500 kcal / 9 ≈ 55.6g
    assert abs(macros["fat_g"] - 55.6) < 0.1
