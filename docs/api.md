# NutriPulse API Reference

Base URL: `http://localhost:8000`

Interactive docs (Swagger UI): http://localhost:8000/docs

---

## Authentication

All protected endpoints require an `Authorization: Bearer <token>` header.

### POST /api/auth/register
Create a new account.

**Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword",
  "full_name": "Jane Doe"
}
```

**Response 201:**
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer"
}
```

### POST /api/auth/login
Exchange credentials for tokens.

**Body (form-encoded):**
```
username=user@example.com&password=securepassword
```

### GET /api/auth/me 🔒
Returns the authenticated user profile.

---

## Meals

### POST /api/meals/analyze-photo 🔒
Upload a food photo and get AI nutrition analysis without saving.

**Multipart:** `file` (image)

**Response 200:**
```json
{
  "analysis": {
    "foods": [
      {"name": "Grilled Salmon", "quantity": 180, "unit": "g", "calories": 370, ...}
    ],
    "confidence": 0.91,
    "notes": ""
  }
}
```

### POST /api/meals/ 🔒
Create a meal with manually entered items.

```json
{
  "meal_type": "lunch",
  "notes": "Post-workout meal",
  "items": [
    {"food_name": "Brown Rice", "quantity": 180, "unit": "g", "calories": 216, "protein_g": 5, "carbs_g": 44, "fat_g": 1.8, "fiber_g": 3.5, "sugar_g": 0.7}
  ]
}
```

### GET /api/meals/ 🔒
List meals. Optional: `?on_date=2026-03-17&limit=20&offset=0`

### DELETE /api/meals/{meal_id} 🔒
Delete a meal by ID.

---

## Analytics

### GET /api/analytics/today 🔒
Today's calorie and macro progress vs targets.

### GET /api/analytics/daily/{date} 🔒
Nutrition summary for a specific date (YYYY-MM-DD).

### GET /api/analytics/weekly 🔒
Last 7 days of daily summaries.

### POST /api/analytics/wearable 🔒
Ingest wearable activity data:
```json
{
  "source": "fitbit",
  "sync_date": "2026-03-17",
  "steps": 8500,
  "calories_burned": 420,
  "active_minutes": 45,
  "heart_rate_avg": 72,
  "sleep_hours": 7.5
}
```

---

## AI Coach

### POST /api/coach/chat 🔒
Chat with the AI nutrition coach.

```json
{
  "message": "What should I eat for dinner?",
  "history": [
    {"role": "user", "content": "I want to lose weight"},
    {"role": "assistant", "content": "Great goal! Let's start by..."}
  ]
}
```

**Response:**
```json
{
  "reply": "Based on your remaining macros today, I'd suggest..."
}
```

---

## Health

### GET /health
Liveness probe. Returns `{"status": "ok"}`.
