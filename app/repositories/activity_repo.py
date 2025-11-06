from typing import Optional, List
from sqlmodel import Session, select
from app.models.activity import Activity


class ActivityRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(
        self,
        category: Optional[str] = None,
        arrondissement: Optional[str] = None,
        q: Optional[str] = None,
    ) -> List[Activity]:
        stmt = select(Activity)
        if category:
            stmt = stmt.where(Activity.category == category)
        if arrondissement:
            stmt = stmt.where(Activity.arrondissement == arrondissement)
        if q:
            like = f"%{q}%"
            stmt = stmt.where(
                (Activity.title.like(like)) | (Activity.description.like(like))
            )


