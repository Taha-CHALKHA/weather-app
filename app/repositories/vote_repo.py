from __future__ import annotations
from typing import List
from sqlmodel import Session, select
from app.models.ballot import Ballot
import json

class VoteRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add_ballot(self, city: str, date_iso: str, rankings: list[str]) -> Ballot:
        b = Ballot(city_code=city, date_iso=date_iso,
                   rankings_json=json.dumps(rankings, ensure_ascii=False))
        self.session.add(b)
        self.session.commit()
        self.session.refresh(b)
        return b

    def list_ballots(self, city: str, date_iso: str) -> list[Ballot]:
        stmt = select(Ballot).where(
            Ballot.city_code == city,
            Ballot.date_iso == date_iso
        ).order_by(Ballot.id.asc())
        return self.session.exec(stmt).all()