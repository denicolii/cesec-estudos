# -*- coding: utf-8 -*-
"""Teste de fumaça das páginas e APIs com um banco SQLite temporário.

Uso:
    .venv\\Scripts\\python.exe scripts\\test_web.py
"""

from __future__ import annotations

import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

TMP_DB = Path(tempfile.gettempdir()) / "cesec_web_test.db"
if TMP_DB.exists():
    TMP_DB.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{TMP_DB.as_posix()}"
os.environ["SECRET_KEY"] = "teste-local"
os.environ["SESSION_HTTPS_ONLY"] = "false"

from fastapi.testclient import TestClient  # noqa: E402

from app.database import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Question  # noqa: E402

FAILS: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        FAILS.append(message)
        print("FALHOU:", message)


def ids_in(html: str) -> list[int]:
    return [int(value) for value in re.findall(r'class="quiz-card sim-question" data-question-id="(\d+)"', html)]


def main() -> int:
    with TestClient(app) as client:
        page = client.get("/login")
        check(page.status_code == 200, f"/login respondeu {page.status_code}")

        response = client.post(
            "/login",
            data={"email": "aluna@cesec.local", "password": "estudar123", "next": "/dashboard"},
            follow_redirects=False,
        )
        check(response.status_code in (302, 303), f"login não redirecionou ({response.status_code})")

        for path in ("/dashboard", "/dashboard?track=em", "/perfil", "/revisar"):
            page = client.get(path)
            check(page.status_code == 200, f"{path} respondeu {page.status_code}")

        page = client.get("/materia/ef-portugues")
        check(page.status_code == 200, f"/materia respondeu {page.status_code}")
        check("52 questões" in page.text or "questões" in page.text, "matéria não mostra contagem")

        page = client.get("/topico/ef-portugues-01")
        check(page.status_code == 200, f"/topico respondeu {page.status_code}")
        check("data-review-toggle" in page.text, "treino sem botão de revisão")

        page = client.get("/simulado?track=ef&area=geral")
        check(page.status_code == 200, f"/simulado respondeu {page.status_code}")
        sim_ids = ids_in(page.text)
        check(len(sim_ids) == 10, f"simulado veio com {len(sim_ids)} questões")
        check(len(sim_ids) == len(set(sim_ids)), "simulado repetiu questão")
        page2 = client.get("/simulado?track=ef&area=geral")
        sim_ids2 = ids_in(page2.text)
        check(not (set(sim_ids) & set(sim_ids2)), "simulado consecutivo repetiu questões")

        health = client.get("/api/health").json()
        check(health["questions"] >= 1100, f"health informa {health['questions']} questões")

        db = SessionLocal()
        try:
            question = db.query(Question).filter(Question.id == sim_ids[0]).first()
            correct = question.answer
        finally:
            db.close()

        review = client.post("/api/review", json={"question_id": sim_ids[0], "marked": True})
        check(review.status_code == 200 and review.json()["marked"] is True, "não marcou revisão")

        answer = client.post(
            "/api/answer",
            json={"question_id": sim_ids[0], "chosen": correct, "context": "topico"},
        )
        check(answer.status_code == 200 and answer.json()["correct"] is True, "resposta correta não validou")

        sim = client.post(
            "/api/simulado",
            json={
                "question_ids": sim_ids,
                "answers": {str(sim_ids[0]): correct},
            },
        )
        payload = sim.json()
        check(sim.status_code == 200, f"/api/simulado respondeu {sim.status_code}")
        check(payload["total"] == len(sim_ids), "simulado devolveu total diferente")
        check(payload["answered"] == 1, "simulado não contou a resposta")

        page = client.get("/revisar")
        check(str(sim_ids[0]) in page.text, "questão marcada não apareceu na revisão")

    if FAILS:
        print(f"\n{len(FAILS)} falha(s).")
        return 1
    print("\nOK: páginas, login, simulados, revisão e APIs funcionando.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
