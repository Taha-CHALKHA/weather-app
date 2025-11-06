# app/schemas/vote.py
from __future__ import annotations
from typing import List, Dict, Optional
from pydantic import BaseModel, Field

class BallotIn(BaseModel):
    city: str = Field(examples=["paris"])
    date: str = Field(examples=["2025-11-06"])
    rankings: List[str]  # ex: ["paris-004", "paris-011", "paris-010"]

class BallotOut(BaseModel):
    id: int
    city: str
    date: str
    rankings: List[str]

class PairwiseMatrix(BaseModel):
    wins: Dict[str, Dict[str, int]]  # ex: {"A":{"B":2}, ...}

class CondorcetResult(BaseModel):
    city: str
    date: str
    candidates: List[str]
    winner: Optional[str] = None
    method: str  # "condorcet" | "minimax" | "none"
    pairwise: PairwiseMatrix
    notes: Optional[str] = None