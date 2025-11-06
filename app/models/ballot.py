# app/models/ballot.py
from __future__ import annotations
from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field

class Ballot(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    city_code: str = Field(index=True)        # ex: "paris"
    date_iso: str = Field(index=True)         # ex: "2025-11-06" (YYYY-MM-DD)
    rankings_json: str                        # JSON: ["paris-004","paris-011",...]
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)