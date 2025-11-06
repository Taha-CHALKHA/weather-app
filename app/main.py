# app/main.py
from app.api.routes.votes import router as votes_router
from fastapi import FastAPI
from app.db.base import create_db_and_tables

# Routers
from app.api.routes.weather import router as weather_router
from app.api.routes.air import router as air_router
from app.api.routes.activities import router as activities_router
from app.api.routes.debug import router as debug_router  # si tu as créé le debug

app = FastAPI(title="Weather Activities API", version="0.1.0")


@app.on_event("startup")
def on_startup() -> None:
    create_db_and_tables()


@app.get("/healthz", tags=["health"])
def healthz() -> dict:
    return {"status": "ok"}


# API v1
app.include_router(weather_router, prefix="/api/v1")
app.include_router(air_router, prefix="/api/v1")
app.include_router(activities_router, prefix="/api/v1")
app.include_router(debug_router, prefix="/api/v1")  # optionnel pour /_debug/*
app.include_router(votes_router, prefix="/api/v1")
