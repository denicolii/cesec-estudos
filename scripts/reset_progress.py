# -*- coding: utf-8 -*-
"""Apaga o progresso de estudo e as respostas, mantendo usuários e questões.

Uso:
    .venv\\Scripts\\python scripts\\reset_progress.py
    .venv\\Scripts\\python scripts\\reset_progress.py --user aluna@cesec.local
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.database import SessionLocal  # noqa: E402
from app.models import QuestionAttempt, StudyDay, TopicProgress, User  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", default=None, help="E-mail do usuário (padrão: todos)")
    parser.add_argument("--yes", action="store_true", help="Não pedir confirmação")
    args = parser.parse_args()

    db = SessionLocal()
    try:
        user = None
        if args.user:
            user = db.query(User).filter(User.email == args.user.strip().lower()).first()
            if not user:
                print(f"Usuário não encontrado: {args.user}")
                raise SystemExit(1)

        scope = "todos os usuários" if not user else user.email
        if not args.yes:
            answer = input(f"Apagar progresso e respostas de {scope}? [s/N] ").strip().lower()
            if answer not in ("s", "sim", "y", "yes"):
                print("Cancelado.")
                return

        q_progress = db.query(TopicProgress)
        q_attempts = db.query(QuestionAttempt)
        q_days = db.query(StudyDay)
        if user:
            q_progress = q_progress.filter(TopicProgress.user_id == user.id)
            q_attempts = q_attempts.filter(QuestionAttempt.user_id == user.id)
            q_days = q_days.filter(StudyDay.user_id == user.id)
        removed = q_progress.delete(synchronize_session=False)
        removed += q_attempts.delete(synchronize_session=False)
        removed += q_days.delete(synchronize_session=False)
        db.commit()
        print(f"Pronto. {removed} registro(s) apagado(s) de {scope}.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
