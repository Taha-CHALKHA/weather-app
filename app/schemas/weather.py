# app/schemas/weather.py
from typing import Optional, List
from pydantic import BaseModel

class CurrentWeather(BaseModel):
    temperature_c: float
    wind_speed_kmh: Optional[float] = None
    precipitation_mm: Optional[float] = None
    time: Optional[str] = None

class HourlyPoint(BaseModel):
    time: str
    temperature_c: Optional[float] = None
    precipitation_prob: Optional[float] = None
    wind_speed_kmh: Optional[float] = None

class WeatherResponse(BaseModel):
    provider: str
    latitude: float
    longitude: float
    current: CurrentWeather
    hourly: List[HourlyPoint]