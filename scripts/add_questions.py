# -*- coding: utf-8 -*-
"""Adiciona questões a um banco existente, sem duplicar.

Uso:
    .venv\\Scripts\\python scripts\\add_questions.py data\\exemplo_questoes.json

Formato do arquivo: lista de objetos com:
    subject_slug, topic_slug (opcional), prompt, options (4 ou 5), answer (0..3), explanation
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import curriculum, services  # noqa: E402
from app.database import Base, SessionLocal, engine  # noqa: E402
from app.models import Question  # noqa: E402


def main():
    if len(sys.argv) < 2:
        print("Informe o arquivo JSON. Exemplo: python scripts/add_questions.py data/exemplo_questoes.json")
        raise SystemExit(1)
    path = Path(sys.argv[1])
    if not path.is_absolute():
        path = ROOT / path
    if not path.exists():
        print(f"Arquivo não encontrado: {path}")
        raise SystemExit(1)

    items = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(items, dict):
        items = items.get("questions", [])
    if not isinstance(items, list):
        print("O JSON precisa conter uma lista de questões.")
        raise SystemExit(1)

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    subjects = {s["slug"] for s in curriculum.all_subjects()}
    added = skipped = errors = 0
    try:
        for i, item in enumerate(items, 1):
            try:
                subject = str(item.get("subject_slug", "")).strip()
                prompt = str(item.get("prompt", "")).strip()
                options = [str(o).strip() for o in item.get("options", [])]
                answer = int(item.get("answer"))
                explanation = str(item.get("explanation", "")).strip()
                if subject not in subjects:
                    raise ValueError(f"subject_slug inválido: {subject}")
                if len(options) not in (4, 5) or any(not o for o in options):
                    raise ValueError("a questão precisa de 4 ou 5 alternativas preenchidas")
                if answer not in range(len(options)):
                    raise ValueError("answer precisa ser o índice da alternativa correta")
                if not prompt or not explanation:
                    raise ValueError("prompt e explanation são obrigatórios")
                fp = services.fingerprint(prompt, options)
                if db.query(Question).filter(Question.fingerprint == fp).first():
                    skipped += 1
                    continue
                db.add(Question(
                    subject_slug=subject,
                    topic_slug=item.get("topic_slug"),
                    prompt=prompt,
                    options=options,
                    answer=answer,
                    explanation=explanation,
                    source=item.get("source", "Importada"),
                    fingerprint=fp,
                ))
                db.commit()
                added += 1
            except Exception as exc:
                db.rollback()
                errors += 1
                print(f"  [{i}] erro: {exc}")
        print(f"Adicionadas: {added} | duplicadas ignoradas: {skipped} | erros: {errors}")
        print(f"Total no banco: {db.query(Question).count()}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
