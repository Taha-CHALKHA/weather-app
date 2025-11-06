from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from app.db.session import get_session
from app.db.base import DB_PATH
from app.models.activity import Activity

router = APIRouter(tags=["_debug"])


@router.get("/_debug/db")
def debug_db(session: Session = Depends(get_session)) -> dict:
    rows = session.exec(select(Activity)).all()
    return {
        "db_path": str(DB_PATH),
        "activity_count": len(rows),
        "sample": [
            {"id": a.id, "code": a.code, "title": a.title, "category": a.category}
            for a in rows[:5]
        ],
    }


@router.get("/_debug/activities/direct")
def debug_activities_direct(session: Session = Depends(get_session)):
    # Retour brut pour éliminer tout problème de repo/schéma
    rows = session.exec(select(Activity)).all()
    return [
        {"id": a.id, "code": a.code, "title": a.title, "category": a.category}
        for a in rows
    ]
