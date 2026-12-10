# -*- coding: utf-8 -*-
"""Cria/atualiza o banco local e popula o banco de questões."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import services  # noqa: E402
from app.database import Base, SessionLocal, engine  # noqa: E402
from app.models import Question, TopicProgress, User  # noqa: E402


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        added = services.seed_questions(db)
        services.seed_demo_user(db)
        total = db.query(Question).count()
        print(f"Banco criado/atualizado em: {ROOT / 'cesec.db'}")
        print(f"Questões novas: {added}")
        print(f"Questões no banco: {total}")
        print(f"Usuários: {db.query(User).count()}")
        print(f"Progressos salvos: {db.query(TopicProgress).count()}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
