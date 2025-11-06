# app/api/routes/air.py
from fastapi import APIRouter, Query, HTTPException
from app.services.air_service import AirQualityService
from app.schemas.air import AirQualityResponse

router = APIRouter(tags=["air"])

@router.get("/air", response_model=AirQualityResponse)
async def get_air_quality(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
) -> AirQualityResponse:
    service = AirQualityService()
    try:
        return await service.get_air(lat=lat, lon=lon)
    except Exception as exc:
        # En cas d'erreur provider, on renvoie un 502 avec le détail (URL + body provider)
        raise HTTPException(status_code=502, detail=f"Air provider error: {exc}")