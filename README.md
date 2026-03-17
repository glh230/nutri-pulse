# 🥗 NutriPulse

**AI-Powered Personal Nutrition Coach**

NutriPulse is an open-source, privacy-first nutrition tracking app that uses computer vision to analyze food photos, syncs with wearables (Apple Health, Fitbit, Garmin), and delivers real-time personalized dietary guidance through an AI coach — all without sending your data to third-party ad networks.

[![CI](https://github.com/YOUR_GITHUB_USER/nutri-pulse/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_GITHUB_USER/nutri-pulse/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## ✨ Features

- 📸 **Food Photo Analysis** — Snap a photo; AI identifies food items and estimates macros/micros
- 🤖 **AI Nutrition Coach** — Chat-style coach that answers questions, adjusts goals, and gives meal suggestions
- 📊 **Daily Dashboard** — Visual breakdown of calories, macros, water, and micronutrients
- ⌚ **Wearable Sync** — Pulls activity data from Apple Health / Fitbit / Garmin to adjust calorie targets
- 🎯 **Goal Tracking** — Weight loss, muscle gain, maintenance, or custom macros
- 🔒 **Privacy-First** — Self-hostable; all data stays in your Postgres instance

---

## 🛠 Tech Stack

| Layer       | Technology                              |
|-------------|-----------------------------------------|
| Frontend    | Next.js 14, React, TailwindCSS, shadcn/ui |
| Backend     | FastAPI (Python 3.11), SQLAlchemy 2.0   |
| Database    | PostgreSQL 15, Redis 7 (caching)        |
| AI/ML       | OpenAI GPT-4o Vision, Nutritionix API   |
| Auth        | JWT (python-jose), bcrypt               |
| Deploy      | Docker, Docker Compose, GitHub Actions  |

---

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- OpenAI API key (for food recognition + coach)
- Optional: Nutritionix API key (for extended nutrition DB)

### 1. Clone & Configure

```bash
git clone https://github.com/YOUR_GITHUB_USER/nutri-pulse.git
cd nutri-pulse
cp .env.example .env
# Edit .env with your API keys
```

### 2. Start with Docker Compose

```bash
docker-compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### 3. Local Development (without Docker)

**Backend:**
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

---

## 📖 API Documentation

Interactive Swagger UI: http://localhost:8000/docs

See [docs/api.md](docs/api.md) for full endpoint reference.

---

## 🧪 Running Tests

```bash
# Backend tests
cd backend && pytest -v --cov=. --cov-report=term-missing

# Frontend tests
cd frontend && npm test
```

---

## 🤝 Contributing

1. Fork the repo
2. Create a feature branch (`git checkout -b feat/my-feature`)
3. Commit with conventional commits (`feat:`, `fix:`, `docs:`)
4. Open a PR — CI must pass

---

## 📋 Known Limitations

- Wearable sync currently uses mock data; real OAuth flows for Fitbit/Garmin require registered app credentials
- Food photo analysis accuracy depends on OpenAI Vision API quality and image clarity
- Nutritionix free tier has rate limits (500 req/day); swap to USDA FoodData Central for unlimited free lookups

---

## 📄 License

MIT © 2026 NutriPulse Contributors

---

## 🗺 Roadmap

- [ ] v1.1 — Real Fitbit OAuth integration
- [ ] v1.2 — Barcode scanning for packaged foods
- [ ] v1.3 — Meal planning & grocery list generation
- [ ] v2.0 — Mobile app (React Native)
