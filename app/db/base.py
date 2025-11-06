# app/db/base.py
from pathlib import Path
from sqlmodel import SQLModel, create_engine, Session, select

# ---- DB path absolu (depuis la racine du projet) ----
BASE_DIR = Path(__file__).resolve().parents[2]  # .../project_root/
DB_PATH = BASE_DIR / "app.db"
DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"

engine = create_engine(DATABASE_URL, echo=False)

def create_db_and_tables() -> None:
    from app.models.activity import Activity
    from app.models.user import User
    from app.models.ballot import Ballot 


    # Création tables
    SQLModel.metadata.create_all(engine)

    # Seed si table vide (appel unique)
    try:
        with Session(engine) as session:
            has_any = session.exec(select(Activity)).first()
            if not has_any:
                from app.db.seeds import seed_activities
                count = seed_activities(
                    session=session,
                    json_path=str(BASE_DIR / "data" / "catalogue_activites_paris.json"),
                )
                print(f"[seed] activités insérées : {count}")
            else:
                print("[seed] table Activity déjà peuplée — skip")
    except Exception as e:
        print(f"[seed] ignoré : {e}")

    # Log du chemin DB pour vérification
    print(f"[db] SQLite path = {DB_PATH}")