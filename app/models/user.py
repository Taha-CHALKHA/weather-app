# app/models/user.py
from typing import Optional
from sqlmodel import SQLModel, Field

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    display_name: str
    role: str = "user"          # "user" | "admin"
    password_hash: str = ""     # on implémentera l'auth plus tard
