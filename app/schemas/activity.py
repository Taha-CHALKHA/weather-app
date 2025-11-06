# app/schemas/activity.py
from pydantic import BaseModel

class ActivityRead(BaseModel):
    id: int
    code: str
    title: str
    category: str
    description: str
    location: str
    arrondissement: str
    price_eur: int
    when: str
    source_url: str

    class Config:
        # Pydantic v2 : permet de sérialiser depuis objets ORM/SQLModel
        from_attributes = True