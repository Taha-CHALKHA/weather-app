# app/schemas/air.py
from typing import Optional, List
from pydantic import BaseModel

class AirQualityPoint(BaseModel):
    time: str
    european_aqi: Optional[int] = None
    pm10: Optional[float] = None
    pm2_5: Optional[float] = None
    no2: Optional[float] = None
    o3: Optional[float] = None

class AirQualityResponse(BaseModel):
    provider: str
    latitude: float
    longitude: float
    hourly: List[AirQualityPoint]