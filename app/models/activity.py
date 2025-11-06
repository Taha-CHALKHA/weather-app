# app/models/activity.py
from typing import Optional
from sqlmodel import SQLModel, Field


class Activity(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    code: str = Field(index=True, unique=True)
    title: str
    category: str
    description: str
    location: str
    arrondissement: str
    price_eur: int = 0
    when: str
    source_url: str
