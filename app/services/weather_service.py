# app/services/weather_service.py
from typing import Any, List
import httpx

from app.schemas.weather import WeatherResponse, CurrentWeather, HourlyPoint

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

class WeatherService:
    async def get_forecast(self, lat: float, lon: float) -> WeatherResponse:
        # Variables simples et compatibles avec Open-Meteo
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,precipitation,wind_speed_10m",
            "hourly": "temperature_2m,precipitation_probability,wind_speed_10m",
        }

        # 👇 DEV ONLY — on coupe toute vérification TLS et on ignore le proxy d'environnement
        async with httpx.AsyncClient(
            timeout=20,
            verify=False,      # <- clé de déblocage
            trust_env=False    # <- ignore HTTPS_PROXY/REQUESTS_CA_BUNDLE etc.
        ) as client:
            r = await client.get(OPEN_METEO_URL, params=params)
            r.raise_for_status()
            data: dict[str, Any] = r.json()

        # --- Mapping JSON -> schémas API ---
        current_block = data.get("current", {}) or {}
        hourly_block = data.get("hourly", {}) or {}

        current = CurrentWeather(
            time=current_block.get("time"),
            temperature_c=current_block.get("temperature_2m"),
            precipitation_mm=current_block.get("precipitation"),
            wind_speed_kmh=current_block.get("wind_speed_10m"),
        )

        times: List[str] = hourly_block.get("time", []) or []
        temps: List[float] = hourly_block.get("temperature_2m", []) or []
        probs: List[float] = hourly_block.get("precipitation_probability", []) or []
        winds: List[float] = hourly_block.get("wind_speed_10m", []) or []

        hourly: List[HourlyPoint] = []
        for i, t in enumerate(times):
            hourly.append(HourlyPoint(
                time=t,
                temperature_c=temps[i] if i < len(temps) else None,
                precipitation_prob=probs[i] if i < len(probs) else None,
                wind_speed_kmh=winds[i] if i < len(winds) else None,
            ))

        return WeatherResponse(
            provider="open-meteo",
            latitude=data.get("latitude"),
            longitude=data.get("longitude"),
            current=current,
            hourly=hourly,
        )