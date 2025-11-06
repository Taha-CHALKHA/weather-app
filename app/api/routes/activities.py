# app/api/routes/activities.py
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select

from app.db.session import get_session
from app.schemas.activity import ActivityRead
from app.models.activity import Activity

# Services & reco
from app.services.recommendation import RecommendationService
from app.schemas.recommendation import RecommendationsResponse

# (option) pour logs rapides
import logging
log = logging.getLogger(__name__)

router = APIRouter(tags=["activities"])


# ---------- LISTE ----------
@router.get("/activities", response_model=List[ActivityRead])
def list_activities(
    category: Optional[str] = Query(None, description="Filtre par catégorie"),
    arrondissement: Optional[str] = Query(
        None, description="Filtre par arrondissement (ex: '19e')"),
    q: Optional[str] = Query(
        None, description="Recherche basique titre/description"),
    session: Session = Depends(get_session),
) -> List[ActivityRead]:
    """
    Version simple et robuste : requête directe sur la DB (bypass repo pour éliminer tout doute),
    puis on remettra le repository une fois validé.
    """
    try:
        stmt = select(Activity)
        if category:
            stmt = stmt.where(Activity.category == category)
        if arrondissement:
            stmt = stmt.where(Activity.arrondissement == arrondissement)
        if q:
            like = f"%{q}%"
            stmt = stmt.where((Activity.title.like(like)) |
                              (Activity.description.like(like)))
        rows = session.exec(stmt).all()
        log.info("[/activities] rows=%s (cat=%s, arr=%s, q=%s)",
                 len(rows), category, arrondissement, q)
        return rows or []
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"activities error: {exc}") from exc


# ---------- RECOMMANDATION ----------
@router.get("/activities/recommended", response_model=RecommendationsResponse)
async def recommend_activities(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
    session: Session = Depends(get_session),
) -> RecommendationsResponse:
    try:
        service = RecommendationService()
        res = await service.get_recommendations(session=session, lat=lat, lon=lon)
        log.info("[/activities/recommended] recommended=%s rejected=%s ctx=%s",
                 len(res.recommended), len(res.rejected), res.context)
        return res
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"recommendation error: {exc}") from exc
