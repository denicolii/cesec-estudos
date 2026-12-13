# -*- coding: utf-8 -*-
"""Valida os arquivos de questões por disciplina.

Uso:
    .venv\\Scripts\\python scripts\\validate_questions.py
    .venv\\Scripts\\python scripts\\validate_questions.py data/bank/ef-portugues.json
"""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import curriculum  # noqa: E402

BANK_DIR = ROOT / "data" / "bank"
MIN_QUESTIONS = 50
NEAR_DUPLICATE = 0.86


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def token_set(text: str) -> set[str]:
    return set(normalize(text).split())


def similarity(a: str, b: str) -> float:
    na, nb = normalize(a), normalize(b)
    if na == nb:
        return 1.0
    seq = SequenceMatcher(None, na, nb).ratio()
    ta, tb = token_set(a), token_set(b)
    jac = len(ta & tb) / len(ta | tb) if ta | tb else 0.0
    return max(seq, jac)


def validate_file(path: Path) -> list[str]:
    errors: list[str] = []
    warnings: list[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"JSON inválido: {exc}"]
    if isinstance(data, dict):
        data = data.get("questions", [])
    if not isinstance(data, list):
        return ["o arquivo precisa conter uma lista de questões"]

    subject_slug = path.stem
    subject = curriculum.get_subject(subject_slug)
    if not subject:
        return [f"disciplina desconhecida: {subject_slug}"]
    valid_topics = {t["slug"] for t in subject["topics"]}
    topic_counts: Counter[str] = Counter()
    prompts: list[tuple[int, str]] = []
    answers: Counter[int] = Counter()

    if len(data) < MIN_QUESTIONS:
        errors.append(f"apenas {len(data)} questões; o mínimo é {MIN_QUESTIONS}")

    for index, item in enumerate(data, start=1):
        prefix = f"questão {index}"
        if not isinstance(item, dict):
            errors.append(f"{prefix}: precisa ser um objeto")
            continue
        if item.get("subject_slug") != subject_slug:
            errors.append(f"{prefix}: subject_slug deve ser {subject_slug}")
        topic_slug = item.get("topic_slug")
        if topic_slug not in valid_topics:
            errors.append(f"{prefix}: topic_slug inválido ({topic_slug!r})")
        prompt = str(item.get("prompt", "")).strip()
        options = item.get("options")
        explanation = str(item.get("explanation", "")).strip()
        answer = item.get("answer")
        if len(prompt) < 15:
            errors.append(f"{prefix}: enunciado curto demais")
        if not isinstance(options, list) or len(options) != 4:
            errors.append(f"{prefix}: precisa ter exatamente 4 alternativas")
            options = []
        else:
            clean_options = [str(o).strip() for o in options]
            if any(not o for o in clean_options):
                errors.append(f"{prefix}: alternativa vazia")
            if len({normalize(o) for o in clean_options}) != 4:
                errors.append(f"{prefix}: alternativas repetidas")
        if not isinstance(answer, int) or answer not in range(4):
            errors.append(f"{prefix}: answer precisa ser 0, 1, 2 ou 3")
        else:
            answers[answer] += 1
        if len(explanation) < 20:
            errors.append(f"{prefix}: explicação curta demais")
        for field_name, value in (("enunciado", prompt), ("explicação", explanation), *[(f"alternativa {i+1}", str(o)) for i, o in enumerate(options)]):
            if "\ufffd" in str(value) or "Ã" in str(value) or "Â" in str(value):
                errors.append(f"{prefix}: caractere corrompido em {field_name}")
        if isinstance(topic_slug, str):
            topic_counts[topic_slug] += 1
        prompts.append((index, prompt))

    for topic in subject["topics"]:
        if topic_counts[topic["slug"]] == 0:
            errors.append(f"tópico sem questão: {topic['slug']} ({topic['name']})")

    for i in range(len(prompts)):
        for j in range(i + 1, len(prompts)):
            score = similarity(prompts[i][1], prompts[j][1])
            if score == 1.0:
                errors.append(
                    f"questões {prompts[i][0]} e {prompts[j][0]} são iguais após normalização"
                )
            elif score >= NEAR_DUPLICATE:
                warnings.append(
                    f"questões {prompts[i][0]} e {prompts[j][0]} parecidas ({score:.2f}): "
                    f"{prompts[i][1][:70]!r} / {prompts[j][1][:70]!r}"
                )

    if len(data) >= 20:
        most_common = answers.most_common(1)[0] if answers else (0, 0)
        if most_common[1] > len(data) * 0.55:
            warnings.append(
                f"gabarito concentrado na posição {most_common[0]} ({most_common[1]}/{len(data)})"
            )

    if errors:
        print(f"\nERROS em {path.name} ({len(errors)}):")
        for error in errors:
            print("  -", error)
    if warnings:
        print(f"\nAVISOS em {path.name} ({len(warnings)}):")
        for warning in warnings[:40]:
            print("  -", warning)
        if len(warnings) > 40:
            print(f"  ... e mais {len(warnings) - 40} avisos")
    if not errors:
        print(
            f"OK {path.name}: {len(data)} questões, {len(topic_counts)} tópicos cobertos, "
            f"gabarito {dict(sorted(answers.items()))}"
        )
    return errors


def main() -> int:
    if len(sys.argv) > 1:
        paths = [Path(arg) for arg in sys.argv[1:]]
        paths = [p if p.is_absolute() else ROOT / p for p in paths]
    else:
        paths = sorted(BANK_DIR.glob("*.json"))
    if not paths:
        print("Nenhum arquivo de questões encontrado em data/bank.")
        return 1
    total_errors = 0
    for path in paths:
        total_errors += len(validate_file(path))
    print(f"\nArquivos validados: {len(paths)} | erros totais: {total_errors}")
    return 1 if total_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
