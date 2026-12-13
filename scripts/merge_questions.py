# -*- coding: utf-8 -*-
"""Une os arquivos por disciplina no banco único, removendo duplicatas.

Uso:
    .venv\\Scripts\\python scripts\\merge_questions.py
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
OUTPUT = ROOT / "data" / "questions_bank.json"
SOURCE = "Banco SESEC 2026"
MIN_PER_SUBJECT = 50
NEAR_DUPLICATE = 0.90


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def similarity(a: str, b: str) -> float:
    na, nb = normalize(a), normalize(b)
    if na == nb:
        return 1.0
    seq = SequenceMatcher(None, na, nb).ratio()
    ta, tb = set(na.split()), set(nb.split())
    jac = len(ta & tb) / len(ta | tb) if ta | tb else 0.0
    return max(seq, jac)


def load_file(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("questions", [])
    if not isinstance(data, list):
        raise ValueError(f"{path.name}: esperava uma lista")
    return data


def main() -> int:
    subject_order = {s["slug"]: i for i, s in enumerate(curriculum.all_subjects())}
    topic_order = {
        topic["slug"]: i for i, topic in enumerate(curriculum.all_topics())
    }
    files = sorted(
        p for p in BANK_DIR.glob("*.json") if not p.name.startswith("_")
    )
    if not files:
        print("Nenhum arquivo em data/bank.")
        return 1

    merged: list[dict] = []
    # Todo enunciado repetido exatamente é descartado, mesmo entre disciplinas.
    # Enunciados apenas parecidos são descartados dentro da mesma trilha, que é
    # o universo de onde saem os simulados.
    seen_exact: set[str] = set()
    seen_near: list[tuple[str, str]] = []  # (normalized, track_slug)
    dropped = 0
    dropped_near = 0
    for path in files:
        items = load_file(path)
        for item in items:
            item = dict(item)
            item["source"] = SOURCE
            prompt = str(item.get("prompt", "")).strip()
            normalized = normalize(prompt)
            subject = curriculum.get_subject(str(item.get("subject_slug")))
            track_slug = subject["track_slug"] if subject else "ef"
            if normalized in seen_exact:
                dropped += 1
                continue
            near = False
            for other_norm, other_track in seen_near:
                if other_track != track_slug:
                    continue
                if similarity(normalized, other_norm) >= NEAR_DUPLICATE:
                    near = True
                    break
            if near:
                dropped_near += 1
                continue
            seen_exact.add(normalized)
            seen_near.append((normalized, track_slug))
            merged.append(item)

    merged.sort(
        key=lambda q: (
            subject_order.get(q.get("subject_slug"), 999),
            topic_order.get(q.get("topic_slug"), 999),
        )
    )

    counts = Counter(q.get("subject_slug") for q in merged)
    topic_counts = Counter(q.get("topic_slug") for q in merged)
    problems = []
    for subject in curriculum.all_subjects():
        count = counts.get(subject["slug"], 0)
        if count < MIN_PER_SUBJECT:
            problems.append(f"{subject['slug']}: {count} questões (mínimo {MIN_PER_SUBJECT})")
        for topic in subject["topics"]:
            if topic_counts.get(topic["slug"], 0) == 0:
                problems.append(f"tópico sem questão: {topic['slug']}")

    OUTPUT.write_text(
        json.dumps(merged, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Arquivos lidos: {len(files)}")
    print(f"Questões no banco: {len(merged)}")
    print(f"Descartadas: {dropped} idênticas, {dropped_near} muito parecidas")
    print("Por disciplina:")
    for subject in curriculum.all_subjects():
        print(f"  {subject['slug']:28} {counts.get(subject['slug'], 0):3}")
    print(f"Arquivo gerado: {OUTPUT}")
    if problems:
        print("\nPROBLEMAS:")
        for problem in problems:
            print("  -", problem)
        return 1
    print("\nOK: todas as disciplinas têm pelo menos 50 questões e todos os tópicos foram cobertos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
