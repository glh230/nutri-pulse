"""Tests for meal routes."""
import pytest


async def _register_and_login(client, suffix="meal"):
    reg = await client.post("/api/auth/register", json={
        "email": f"{suffix}@test.com",
        "password": "testpass123",
        "full_name": "Meal Tester",
    })
    return reg.json()["access_token"]


@pytest.mark.asyncio
async def test_create_meal_manual(client):
    token = await _register_and_login(client, "mealcreate")
    resp = await client.post("/api/meals/", json={
        "meal_type": "lunch",
        "items": [
            {"food_name": "Chicken Breast", "quantity": 150, "unit": "g",
             "calories": 248, "protein_g": 46, "carbs_g": 0, "fat_g": 5,
             "fiber_g": 0, "sugar_g": 0},
        ],
    }, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["total_calories"] == 248
    assert data["meal_type"] == "lunch"
    assert len(data["items"]) == 1


@pytest.mark.asyncio
async def test_list_meals(client):
    token = await _register_and_login(client, "meallist")
    # Add a meal first
    await client.post("/api/meals/", json={
        "meal_type": "breakfast",
        "items": [{"food_name": "Oats", "quantity": 80, "unit": "g",
                   "calories": 300, "protein_g": 10, "carbs_g": 55, "fat_g": 6,
                   "fiber_g": 4, "sugar_g": 1}],
    }, headers={"Authorization": f"Bearer {token}"})

    resp = await client.get("/api/meals/", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


@pytest.mark.asyncio
async def test_delete_meal(client):
    token = await _register_and_login(client, "mealdel")
    create = await client.post("/api/meals/", json={
        "meal_type": "dinner",
        "items": [{"food_name": "Salmon", "quantity": 200, "unit": "g",
                   "calories": 412, "protein_g": 40, "carbs_g": 0, "fat_g": 25,
                   "fiber_g": 0, "sugar_g": 0}],
    }, headers={"Authorization": f"Bearer {token}"})
    meal_id = create.json()["id"]

    del_resp = await client.delete(f"/api/meals/{meal_id}", headers={"Authorization": f"Bearer {token}"})
    assert del_resp.status_code == 204


@pytest.mark.asyncio
async def test_delete_meal_not_owned(client):
    token1 = await _register_and_login(client, "owner1")
    token2 = await _register_and_login(client, "owner2")

    create = await client.post("/api/meals/", json={
        "meal_type": "snack",
        "items": [{"food_name": "Apple", "quantity": 1, "unit": "piece",
                   "calories": 95, "protein_g": 0, "carbs_g": 25, "fat_g": 0,
                   "fiber_g": 4, "sugar_g": 19}],
    }, headers={"Authorization": f"Bearer {token1}"})
    meal_id = create.json()["id"]

    # Token2 should NOT be able to delete token1's meal
    resp = await client.delete(f"/api/meals/{meal_id}", headers={"Authorization": f"Bearer {token2}"})
    assert resp.status_code == 404
