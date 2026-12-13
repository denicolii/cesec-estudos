# -*- coding: utf-8 -*-
"""Banco de questões do CESEC Estudos.

O conteúdo fica em ``data/questions_bank.json`` para facilitar a revisão e a
importação de novas questões sem mexer no código da aplicação.
"""

from __future__ import annotations

import json
from pathlib import Path

BANK_FILE = Path(__file__).resolve().parent.parent / "data" / "questions_bank.json"

if not BANK_FILE.exists():
    raise FileNotFoundError(
        f"Banco de questões não encontrado: {BANK_FILE}. "
        "Rode scripts/merge_questions.py para gerá-lo."
    )

QUESTIONS: list[dict] = json.loads(BANK_FILE.read_text(encoding="utf-8"))
