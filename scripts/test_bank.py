# -*- coding: utf-8 -*-
"""Teste ponta a ponta do banco de questões e do sorteio.

Uso:
    .venv\\Scripts\\python scripts\\test_bank.py
"""

from __future__ import annotations

import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

TMP_DB = Path(tempfile.gettempdir()) / "cesec_bank_test.db"
if TMP_DB.exists():
    TMP_DB.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{TMP_DB.as_posix()}"

from sqlalchemy import func  # noqa: E402

from app import curriculum, services  # noqa: E402
from app.database import Base, SessionLocal, engine  # noqa: E402
from app.models import Question, QuestionAttempt, User  # noqa: E402
from app.questions_data import QUESTIONS  # noqa: E402

FAILS: list[str] = []
WARNS: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        FAILS.append(message)


def corrupted(text: str) -> bool:
    if "\ufffd" in text or "Ã" in text or "Â" in text:
        return True
    # "n?o", "voc?" e afins: acento trocado por interrogação.
    return re.search(r"[a-zà-ú]\?[a-zà-ú]", text) is not None


def main() -> int:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        added = services.seed_questions(db)
        services.seed_demo_user(db)
        user = db.query(User).first()
        total = services.active_question_count(db)
        print(f"Questões no arquivo: {len(QUESTIONS)} | novas no banco: {added} | ativas: {total}")

        by_subject = dict(
            services.active_questions(db)
            .with_entities(Question.subject_slug, func.count(Question.id))
            .group_by(Question.subject_slug)
            .all()
        )
        for subject in curriculum.all_subjects():
            slug = subject["slug"]
            count = by_subject.get(slug, 0)
            check(count >= 50, f"{slug}: apenas {count} questões (mínimo 50)")
            unique = {q.id for q in services.subject_questions(db, user.id, slug, 60)}
            check(len(unique) >= 50, f"{slug}: sorteio devolveu só {len(unique)} questões distintas")

        # Encoding e estrutura.
        for question in services.active_questions(db).all():
            fields = [question.prompt, question.explanation, *question.options]
            for value in fields:
                check(not corrupted(str(value)), f"questão {question.id}: texto corrompido")
            check(len(question.options) == 4, f"questão {question.id}: não tem 4 alternativas")
            check(0 <= question.answer < 4, f"questão {question.id}: gabarito inválido")
            check(
                question.topic_slug in {t["slug"] for t in curriculum.get_subject(question.subject_slug)["topics"]},
                f"questão {question.id}: tópico inválido ({question.topic_slug})",
            )

        # Simulados: nenhuma repetição dentro da mesma prova.
        for track_slug in ("ef", "em"):
            duplicate_rounds = 0
            for _ in range(30):
                questions = services.simulado_questions(db, user.id, track_slug, None, 10)
                ids = [q.id for q in questions]
                if len(ids) != len(set(ids)):
                    duplicate_rounds += 1
            check(
                duplicate_rounds == 0,
                f"{track_slug}: {duplicate_rounds} simulados com questão repetida",
            )
            area_ids = []
            track = curriculum.get_track(track_slug)
            for area in track["areas"]:
                area_ids.append(area["slug"])
                questions = services.simulado_questions(db, user.id, track_slug, area["slug"], 10)
                ids = [q.id for q in questions]
                check(
                    len(ids) == len(set(ids)),
                    f"{track_slug}/{area['slug']}: questão repetida no simulado",
                )
                check(
                    len(ids) == min(10, services.area_question_counts(db, track_slug).get(area["slug"], 0)),
                    f"{track_slug}/{area['slug']}: simulado incompleto",
                )

        # Treino de tópico: sem repetição e priorizando inéditas.
        topic = curriculum.get_topic("ef-matematica-01") or curriculum.all_topics()[0]
        first, _ = services.topic_questions(db, user.id, topic, 8)
        ids = [q.id for q in first]
        check(len(ids) == len(set(ids)), "treino: questão repetida na mesma bateria")
        check(len(ids) == 8, f"treino: veio com {len(ids)} questões")

        # Depois de responder tudo, a próxima bateria deve ser diferente.
        for question in first:
            db.add(
                QuestionAttempt(
                    user_id=user.id,
                    question_id=question.id,
                    chosen=question.answer,
                    is_correct=True,
                    context="topico",
                )
            )
        db.commit()
        second, _ = services.topic_questions(db, user.id, topic, 8)
        second_ids = [q.id for q in second]
        check(
            not (set(ids) & set(second_ids)),
            "treino: repetiu questões já respondidas antes de esgotar as inéditas",
        )
        check(len(second_ids) == len(set(second_ids)), "treino 2: questão repetida na bateria")

        # Fila de revisão: questão errada entra automaticamente.
        wrong_question = second[0]
        before = services.user_stats(db, user.id, "ef")["review_count"]
        services.ensure_review(db, user.id, wrong_question.id)
        db.commit()
        after = services.user_stats(db, user.id, "ef")["review_count"]
        check(after == before + 1, "revisão: questão errada não entrou na fila")
    finally:
        db.close()

    if WARNS:
        print("\nAVISOS:")
        for warning in WARNS:
            print("  -", warning)
    if FAILS:
        print(f"\nFALHAS ({len(FAILS)}):")
        for fail in FAILS:
            print("  -", fail)
        return 1
    print("\nOK: banco, encoding, simulados, treinos e revisão funcionando.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
