"""
Main FastAPI application.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from .config import settings
from .database import engine, Base
from .api import schedules

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Cognitive-Aware Task Scheduler API with NASA TLX fatigue analysis"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(schedules.router)

# Serve frontend static files
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version
    }


@app.get("/api/info")
async def app_info():
    """Application information."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "description": "Cognitive-Aware Task Scheduler with NASA TLX fatigue analysis",
        "features": [
            "Single LLM call for task structuring",
            "Deterministic NASA TLX fatigue analysis",
            "Cognitive-aware timetable generation",
            "Fixed task integration",
            "Energy-based scheduling",
            "Task diversification",
            "Burnout prevention"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
