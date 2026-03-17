"""
NutriPulse — FastAPI application entry point.

Registers all routers, middleware, startup/shutdown events,
and exposes the OpenAPI schema at /docs.
"""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import get_settings
from database import create_tables
from routes import auth, meals, analytics, coach

# ── Logging ───────────────────────────────────────────────────────────────────
settings = get_settings()
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger("nutripulse")


# ── Lifespan (startup / shutdown) ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("NutriPulse starting up…")
    await create_tables()
    # Ensure uploads directory exists
    os.makedirs("uploads", exist_ok=True)
    yield
    logger.info("NutriPulse shutting down.")


# ── App factory ───────────────────────────────────────────────────────────────
def create_app() -> FastAPI:
    app = FastAPI(
        title="NutriPulse API",
        description="AI-powered personal nutrition coach — REST API",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Static file serving for uploaded food photos
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

    # Routers
    app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
    app.include_router(meals.router, prefix="/api/meals", tags=["Meals"])
    app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
    app.include_router(coach.router, prefix="/api/coach", tags=["AI Coach"])

    @app.get("/health", tags=["Health"])
    async def health_check():
        """Simple liveness probe for Docker/Kubernetes."""
        return {"status": "ok", "service": "nutripulse-api", "version": "1.0.0"}

    return app


app = create_app()
