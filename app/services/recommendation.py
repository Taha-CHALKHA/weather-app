# app/services/recommendation.py
from __future__ import annotations
from typing import List, Tuple

from sqlmodel import Session, select

from app.models.activity import Activity
from app.services.weather_service import WeatherService
from app.services.air_service import AirQualityService
from app.schemas.activity import ActivityRead
from app.schemas.recommendation import ActivityRecommendation, RecommendationsResponse

# --- Seuils (on externalisera plus tard dans config.yaml) ---
MAX_OUTDOOR_PRECIP_PROB = 0.40   # 40 %
MIN_OUTDOOR_TEMP_C = 8.0    # °C
MAX_OUTDOOR_WIND_KMH = 45.0   # km/h
MAX_OUTDOOR_EU_AQI = 80     # indice EAQI

# --- Catégories outdoor (simples) ---
OUTDOOR_CATEGORIES = {
    "Balade", "Nature & plein air", "Balade urbaine", "Patrimoine", "Sport"
}


def _is_outdoor(category: str | None) -> bool:
    return (category or "") in OUTDOOR_CATEGORIES


def _extract_env(weather, air) -> Tuple[float, float, float, int]:
    """
    Retourne (temp_c, wind_kmh, precip_prob_0_1, eu_aqi) avec des valeurs par défaut
    si la donnée manque côté provider.
    """
    # Température & vent actuels
    temp_c = getattr(getattr(weather, "current", None), "temperature_c", None)
    wind_kmh = getattr(getattr(weather, "current", None),
                       "wind_speed_kmh", None)

    # Probabilité de pluie sur les prochaines heures
    precip_prob = 0.0
    hourly_weather = getattr(weather, "hourly", None) or []
    for hp in hourly_weather:
        if getattr(hp, "precipitation_prob", None) is not None:
            try:
                precip_prob = float(hp.precipitation_prob) / 100.0
                break
            except Exception:
                pass

    # AQI (on prend le 1er point horaire dispo)
    eu_aqi = 40  # valeur par défaut "air correct"
    hourly_air = getattr(air, "hourly", None) or []
    for ap in hourly_air:
        if getattr(ap, "european_aqi", None) is not None:
            try:
                eu_aqi = int(ap.european_aqi)
                break
            except Exception:
                pass

    # Valeurs par défaut si absentes
    if temp_c is None:
        temp_c = 20.0
    if wind_kmh is None:
        wind_kmh = 10.0

    return temp_c, wind_kmh, precip_prob, eu_aqi


def _score_activity(
    is_outdoor: bool,
    temp_c: float,
    wind_kmh: float,
    precip_prob: float,
    eu_aqi: int,
) -> Tuple[float, List[str], bool, List[str]]:
    """
    Calcule score & raisons. Retourne: (score, reasons, rejected, reject_reasons)
    """
    reasons: List[str] = []
    reject_reasons: List[str] = []
    rejected = False

    if is_outdoor:
        # conditions "bloquantes" plein air
        if precip_prob > MAX_OUTDOOR_PRECIP_PROB:
            rejected = True
            reject_reasons.append(
                f"Pluie {int(precip_prob*100)}% > {int(MAX_OUTDOOR_PRECIP_PROB*100)}%")
        if temp_c < MIN_OUTDOOR_TEMP_C:
            rejected = True
            reject_reasons.append(
                f"Température {temp_c:.1f}°C < {MIN_OUTDOOR_TEMP_C}°C")
        if wind_kmh > MAX_OUTDOOR_WIND_KMH:
            rejected = True
            reject_reasons.append(
                f"Vent {wind_kmh:.0f} km/h > {MAX_OUTDOOR_WIND_KMH} km/h")
        if eu_aqi > MAX_OUTDOOR_EU_AQI:
            rejected = True
            reject_reasons.append(
                f"AQI {eu_aqi} > {MAX_OUTDOOR_EU_AQI}")

        score = 60.0
        if not rejected:
            # petits bonus si météo très favorable
            if precip_prob < 0.20:
                score += 15
                reasons.append("Faible risque de pluie")
            if 18 <= temp_c <= 28:
                score += 10
                reasons.append("Température agréable")
            if wind_kmh < 20:
                score += 5
                reasons.append("Vent faible")
            if eu_aqi <= 40:
                score += 5
                reasons.append("Air de bonne qualité")
            reasons.insert(0, "Plein air probable OK")
        else:
            reasons.insert(0, "Plein air déconseillé")
    else:
        # intérieur : jamais "rejeté"
        score = 50.0
        if precip_prob > 0.50:
            score += 10
            reasons.append("Pluie annoncée → intérieur recommandé")
        if temp_c < 10:
            score += 5
            reasons.append("Froid → intérieur recommandé")
        if eu_aqi > 80:
            score += 5
            reasons.append("Air médiocre → intérieur recommandé")
        reasons.insert(0, "Intérieur adapté")

    return score, reasons, rejected, reject_reasons


class RecommendationService:
    async def get_recommendations(self, session: Session, lat: float, lon: float) -> RecommendationsResponse:
        # 1) Récupération providers (robuste aux blocs manquants)
        weather = await WeatherService().get_forecast(lat=lat, lon=lon)
        air = await AirQualityService().get_air(lat=lat, lon=lon)
        temp_c, wind_kmh, precip_prob, eu_aqi = _extract_env(weather, air)

        # 2) Activités depuis la DB (pas via repo pour éviter un None inattendu)
        activities: List[Activity] = session.exec(select(Activity)).all() or []

        recommended: List[ActivityRecommendation] = []
        rejected: List[ActivityRecommendation] = []

        # 3) Scoring
        for a in activities:
            is_out = _is_outdoor(a.category)
            score, reasons, is_rejected, reject_reasons = _score_activity(
                is_out, temp_c, wind_kmh, precip_prob, eu_aqi
            )
            rec = ActivityRecommendation(
                activity=ActivityRead.model_validate(a, from_attributes=True),
                is_outdoor=is_out,
                score=round(score, 1),
                reasons=reasons,
                rejected=is_rejected,
                reject_reasons=reject_reasons,
            )
            (rejected if is_rejected else recommended).append(rec)

        # 4) Tri décroissant par score pour les recommandées
        recommended.sort(key=lambda x: x.score, reverse=True)

        context = {
            "latitude": lat,
            "longitude": lon,
            "temp_c": temp_c,
            "wind_kmh": wind_kmh,
            "precip_prob_pct": int(precip_prob * 100),
            "european_aqi": eu_aqi,
            "thresholds": {
                "max_precip_prob_outdoor_pct": int(MAX_OUTDOOR_PRECIP_PROB * 100),
                "min_temp_outdoor_c": MIN_OUTDOOR_TEMP_C,
                "max_wind_outdoor_kmh": MAX_OUTDOOR_WIND_KMH,
                "max_eu_aqi_outdoor": MAX_OUTDOOR_EU_AQI,
            },
        }

        return RecommendationsResponse(
            context=context,
            recommended=recommended,
            rejected=rejected,
        )
