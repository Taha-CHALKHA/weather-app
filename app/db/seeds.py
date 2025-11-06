# app/db/seeds.py
from pathlib import Path
import json
import re
from typing import Any, Optional
from sqlmodel import Session, select
from app.models.activity import Activity


def _slugify(text: str) -> str:
    # très simple : minuscules, remplace espaces/accents/symboles
    s = text.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s)          # supprime ponctuation
    s = re.sub(r"[\s_-]+", "-", s)          # espaces -> tirets
    s = s.strip("-")
    return s


def _read_json(path: Path) -> list[dict[str, Any]]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        raise RuntimeError(f"Lecture JSON impossible ({path}): {e}") from e


def seed_activities(session: Session, json_path: str = "data/catalogue_activites_paris.json") -> int:
    p = Path(json_path)
    if not p.exists():
        print(f"[seed] fichier absent : {json_path}")
        return 0

    rows = _read_json(p)
    if not isinstance(rows, list):
        raise RuntimeError("Le JSON d'activités doit être une liste d'objets")

    added = 0
    for item in rows:
        if not isinstance(item, dict):
            continue

        # Accepte id OU code ; sinon dérive un code depuis le titre
        raw_id: Optional[str] = item.get("id") or item.get("code")
        title = item.get("title") or "Activité"
        code = raw_id or _slugify(title)

        exists = session.exec(select(Activity).where(
            Activity.code == code)).first()
        if exists:
            continue

        session.add(Activity(
            code=code,
            title=title,
            category=item.get("category", "Divers"),
            description=item.get("description", ""),
            location=item.get("location", ""),
            arrondissement=item.get("arrondissement", ""),
            price_eur=int(item.get("price_eur", 0) or 0),
            when=item.get("when", ""),
            source_url=item.get("source_url", ""),
        ))
        added += 1

    session.commit()
    return added
