# app/schemas/recommendation.py
from typing import List, Optional
from pydantic import BaseModel
from app.schemas.activity import ActivityRead

class ActivityRecommendation(BaseModel):
    activity: ActivityRead
    is_outdoor: bool
    score: float
    reasons: List[str] = []
    rejected: bool = False
    reject_reasons: List[str] = []

class RecommendationsResponse(BaseModel):
    context: dict  # météo/air simplifiés
    recommended: List[ActivityRecommendation]
    rejected: List[ActivityRecommendation]

    class Config:
        from_attributes = True