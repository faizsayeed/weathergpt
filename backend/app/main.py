from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.models import models
from app.routes import alerts, chat, locations, weather


# Create database tables
Base.metadata.create_all(bind=engine)


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="WeatherGPT - Conversational AI for Weather Intelligence",
    version="1.0.0",
)


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register routers
app.include_router(weather.router)
app.include_router(locations.router)
app.include_router(alerts.router)
app.include_router(chat.router)

# Root endpoint
@app.get("/")
def root():
    return {
        "name": "WeatherGPT",
        "status": "running",
        "message": "WeatherGPT API is running successfully",
        "docs": "/docs",
        "health": "/api/health",
    }


# Health endpoint
@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": "WeatherGPT",
        "message": "Backend is running",
    }