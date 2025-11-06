# app/api/routes/weather.py
from fastapi import APIRouter, Query, HTTPException
from app.services.weather_service import WeatherService
from app.schemas.weather import WeatherResponse

router = APIRouter(tags=["weather"])

@router.get("/weather", response_model=WeatherResponse)
async def get_weather(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
) -> WeatherResponse:
    service = WeatherService()
    try:
        return await service.get_forecast(lat=lat, lon=lon)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Weather provider error: {exc}")