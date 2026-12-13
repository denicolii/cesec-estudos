# -*- coding: utf-8 -*-
"""Gera um arquivo de especificação por disciplina para a produção do banco.

Uso:
    .venv\\Scripts\\python scripts\\build_question_specs.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import curriculum  # noqa: E402

OUT_DIR = ROOT / "data" / "bank" / "_specs"

RULES = [
    "Escreva em português do Brasil com acentuação correta e UTF-8 limpo.",
    "Cada questão deve ter enunciado próprio, 4 alternativas (A-D), apenas 1 correta e explicação curta.",
    "Não repita a mesma pergunta nem varie apenas uma palavra; cada questão deve cobrar um fato/habilidade diferente.",
    "Distribua o gabarito entre as posições 0, 1, 2 e 3 (A, B, C, D) de forma equilibrada.",
    "As alternativas erradas devem ser plausíveis, mas claramente incorretas para quem domina o conteúdo.",
    "Cubra TODOS os tópicos listados, com pelo menos 1 questão por tópico e prioridade para os tópicos com mais peso.",
    "Use somente os topic_slug e subject_slug informados neste arquivo.",
    "Não use imagens, tabelas externas ou links; o enunciado precisa ser autossuficiente.",
    "Para cálculos, confira o resultado e escreva as alternativas com valores plausíveis.",
    "A explicação deve dizer o porquê da alternativa correta em 1 ou 2 frases.",
]

SCHEMA = {
    "subject_slug": "slug-da-disciplina",
    "topic_slug": "slug-do-topico",
    "prompt": "Enunciado completo da questão?",
    "options": ["Alternativa A", "Alternativa B", "Alternativa C", "Alternativa D"],
    "answer": 0,
    "explanation": "Comentário curto explicando o gabarito.",
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    count = 0
    for subject in curriculum.all_subjects():
        spec = {
            "subject_slug": subject["slug"],
            "subject_name": subject["name"],
            "track_slug": subject["track_slug"],
            "track_name": subject["track_name"],
            "area_name": subject["area_name"],
            "level": subject["track_name"],
            "required_questions": 52,
            "minimum_questions": 50,
            "rules": RULES,
            "schema_example": SCHEMA,
            "topics": [
                {"slug": topic["slug"], "name": topic["name"]}
                for topic in subject["topics"]
            ],
            "output_file": f"cesec-estudos/data/bank/{subject['slug']}.json",
        }
        path = OUT_DIR / f"{subject['slug']}.json"
        path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
        count += 1
        print(f"criado: {path}")
    print(f"total de especificações: {count}")


if __name__ == "__main__":
    main()
