# -*- coding: utf-8 -*-
"""Popula o banco de produção (Postgres) com o banco de questões novo.

Uso (com DATABASE_URL apontando para o Postgres de produção):
    .venv\\Scripts\\python scripts\\seed_production.py
"""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import curriculum, services  # noqa: E402
from app.config import DATABASE_URL  # noqa: E402
from app.database import Base, SessionLocal, engine  # noqa: E402
from app.models import Question  # noqa: E402


def main() -> int:
    if "postgres" not in DATABASE_URL:
        print("Recusando: DATABASE_URL não aponta para Postgres.")
        return 1
    print("Banco:", DATABASE_URL.split("@")[-1].split("/")[0])
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        added = services.seed_questions(db)
        services.seed_demo_user(db)
        counts = Counter(
            row[0]
            for row in services.active_questions(db)
            .with_entities(Question.subject_slug)
            .all()
        )
        total = services.active_question_count(db)
        print(f"Questões novas: {added}")
        print(f"Questões ativas: {total}")
        missing = []
        for subject in curriculum.all_subjects():
            count = counts.get(subject["slug"], 0)
            print(f"  {subject['slug']:26} {count:3}")
            if count < 50:
                missing.append(subject["slug"])
        if missing:
            print("Abaixo de 50:", ", ".join(missing))
            return 1
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
