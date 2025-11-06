# app/services/air_service.py
from typing import Any, List
import httpx
from app.schemas.air import AirQualityResponse, AirQualityPoint

OPEN_METEO_AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

class AirQualityService:
    async def get_air(self, lat: float, lon: float) -> AirQualityResponse:
        # IMPORTANT :
        # - Variables conformes à la doc Open-Meteo :
        #   european_aqi, pm10, pm2_5, nitrogen_dioxide, ozone
        # - 'time' est renvoyé par défaut (ne PAS l'ajouter dans &hourly)
        params = {
            "latitude": lat,
            "longitude": lon,
            "hourly": "european_aqi,pm10,pm2_5,nitrogen_dioxide,ozone",
            "timezone": "auto",
        }

        # DEV ONLY: on contourne TLS/proxy d'entreprise pour débloquer
        async with httpx.AsyncClient(
            timeout=20,
            verify=False,   # désactive la vérification du certificat en DEV
            trust_env=False # ignore les proxies/CA d'environnement
        ) as client:
            r = await client.get(OPEN_METEO_AIR_URL, params=params)
            try:
                r.raise_for_status()
            except httpx.HTTPStatusError as e:
                detail = f"HTTP {r.status_code} from provider; url={r.url}; body={r.text}"
                raise RuntimeError(detail) from e

            data: dict[str, Any] = r.json()

        hourly_block = data.get("hourly", {}) or {}
        times: List[str] = hourly_block.get("time", []) or []
        aqi: List[int] = hourly_block.get("european_aqi", []) or []
        pm10: List[float] = hourly_block.get("pm10", []) or []
        pm25: List[float] = hourly_block.get("pm2_5", []) or []
        # ⚠️ Clés de l'API : nitrogen_dioxide & ozone (et non no2/o3)
        no2_vals: List[float] = hourly_block.get("nitrogen_dioxide", []) or []
        o3_vals:  List[float] = hourly_block.get("ozone", []) or []

        hourly_points: List[AirQualityPoint] = []
        for i, t in enumerate(times):
            hourly_points.append(AirQualityPoint(
                time=t,
                european_aqi=aqi[i] if i < len(aqi) else None,
                pm10=pm10[i] if i < len(pm10) else None,
                pm2_5=pm25[i] if i < len(pm25) else None,
                no2=no2_vals[i] if i < len(no2_vals) else None,
                o3=o3_vals[i] if i < len(o3_vals) else None,
            ))

        return AirQualityResponse(
            provider="open-meteo-air",
            latitude=data.get("latitude"),
            longitude=data.get("longitude"),
            hourly=hourly_points,
        )