# app/api/routes/votes.py
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from app.db.session import get_session
from app.schemas.vote import BallotIn, CondorcetResult
from app.services.voting_service import VotingService

router = APIRouter(tags=["votes"])


@router.post("/votes/ballots", response_model=CondorcetResult)
def post_ballot(payload: BallotIn, session: Session = Depends(get_session)) -> CondorcetResult:
    try:
        svc = VotingService()
        return svc.add_ballot_and_compute(session, payload.city, payload.date, payload.rankings)
    except Exception as exc:
        raise HTTPException(
            status_code=400, detail=f"invalid ballot: {exc}") from exc


@router.get("/votes/condorcet/result", response_model=CondorcetResult)
def get_result(city: str, date: str, session: Session = Depends(get_session)) -> CondorcetResult:
    try:
        svc = VotingService()
        return svc.get_result(session, city, date)
    except Exception as exc:
        raise HTTPException(
            status_code=400, detail=f"cannot compute: {exc}") from exc
