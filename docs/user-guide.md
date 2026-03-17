# NutriPulse User Guide

## Getting Started

### 1. Create Your Account
Visit http://localhost:3000 and click **Open Dashboard**. On first run the app
will use a demo token. For production auth, register via the API or the sign-in
page (coming in v1.1).

### 2. Set Your Health Profile
Update your profile via the API (`PUT /api/auth/profile`) or the settings UI:
- **Weight & height** — enables accurate TDEE calculation
- **Goal** — choose from `lose_weight`, `gain_muscle`, `maintain`, `custom`
- **Activity level** — `sedentary` → `very_active`

### 3. Log Your First Meal

**Option A — Photo scan:**
1. Go to the 📸 Scan Meal tab
2. Drag a food photo or click to browse
3. Review the AI-detected foods (edit quantities as needed)
4. Select meal type and click **Save Meal**

**Option B — Manual entry:**
Use the API `POST /api/meals/` with a list of food items and their macros.

### 4. Check Your Progress
The 📊 Today tab shows:
- **Calorie ring** — visual % of daily target consumed
- **Macro bars** — protein, carbs, fat, water progress
- **Meal list** — all logged meals, expandable for item details

### 5. Chat with Your AI Coach
Go to the 🤖 Coach tab and ask anything:
- "What should I eat to hit my protein target?"
- "Is my calorie intake too low today?"
- "Give me a high-fiber snack idea."

The coach knows your profile and today's intake.

---

## Tips

- **Wearable sync**: POST to `/api/analytics/wearable` to import steps and
  calories burned. The app automatically adjusts your calorie target.
- **Confidence scores**: The AI photo analysis shows a confidence %. Edit
  quantities if the estimate looks off — portion estimation is hard!
- **Privacy**: Everything stays in your Postgres instance. Zero telemetry.

---

## Keyboard Shortcuts

| Action          | Shortcut         |
|-----------------|-----------------|
| Send chat msg   | Enter            |
| New line in chat| Shift + Enter    |
