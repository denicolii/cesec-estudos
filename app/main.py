# -*- coding: utf-8 -*-
from __future__ import annotations

import re
from contextlib import asynccontextmanager
from datetime import date, datetime
from urllib.parse import quote

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

from . import curriculum, services
from .auth import hash_password, normalize_email, valid_email, verify_password
from .config import (
    APP_NAME,
    BASE_DIR,
    DEMO_EMAIL,
    DEMO_PASSWORD,
    SECRET_KEY,
    SESSION_HTTPS_ONLY,
)
from .database import Base, SessionLocal, engine, get_db
from .models import Question, QuestionAttempt, StudyDay, TopicProgress, User


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Em producao (Postgres) o banco persiste entre deploys/reinicios.
        # O seed e idempotente e so roda quando falta alguma questao do banco novo.
        from .questions_data import QUESTIONS

        if services.active_question_count(db) < len(QUESTIONS):
            services.seed_questions(db)
        services.seed_demo_user(db)
    finally:
        db.close()
    yield


app = FastAPI(title=APP_NAME, lifespan=lifespan)
app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    session_cookie="cesec_session",
    max_age=60 * 60 * 24 * 30,
    same_site="lax",
    https_only=SESSION_HTTPS_ONLY,
)
app.mount("/static", StaticFiles(directory=BASE_DIR / "app" / "static"), name="static")

templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")
templates.env.globals["app_name"] = APP_NAME
templates.env.globals["current_year"] = date.today().year
templates.env.filters["shortdate"] = lambda d: d.strftime("%d/%m/%Y") if d else ""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def get_user(request: Request, db: Session) -> User | None:
    uid = request.session.get("uid")
    if not uid:
        return None
    return db.get(User, uid)


def login_redirect(request: Request) -> RedirectResponse:
    target = request.url.path
    if request.url.query:
        target += "?" + request.url.query
    return RedirectResponse(f"/login?next={quote(target)}", status_code=303)


def safe_next(value: str | None) -> str:
    if value and value.startswith("/") and not value.startswith("//"):
        return value
    return "/dashboard"


def chosen_track(request: Request, track: str | None = None) -> str:
    if track in ("ef", "em"):
        return track
    cookie = request.cookies.get("track")
    if cookie in ("ef", "em"):
        return cookie
    return "ef"


def render(request: Request, template: str, context: dict, status_code: int = 200, track: str | None = None):
    context.setdefault("request", request)
    context.setdefault("today", date.today())
    response = templates.TemplateResponse(request, template, context, status_code=status_code)
    if track in ("ef", "em"):
        response.set_cookie("track", track, max_age=60 * 60 * 24 * 365, samesite="lax")
    return response


def track_context(request: Request, track_slug: str) -> dict:
    track = curriculum.get_track(track_slug)
    return {
        "track": track,
        "track_slug": track_slug,
        "tracks": curriculum.TRACKS,
    }


def page_user(request: Request, db: Session):
    user = get_user(request, db)
    if not user:
        return None, login_redirect(request)
    return user, None


# ---------------------------------------------------------------------------
# Autenticação
# ---------------------------------------------------------------------------
@app.get("/login")
def login_page(request: Request, next: str = "/dashboard", db: Session = Depends(get_db)):
    user = get_user(request, db)
    if user:
        return RedirectResponse("/dashboard", status_code=303)
    return render(request, "login.html", {
        "next": safe_next(next),
        "error": None,
        "demo_email": DEMO_EMAIL,
        "demo_password": DEMO_PASSWORD,
    })


@app.post("/login")
def login_submit(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    next: str = Form("/dashboard"),
    db: Session = Depends(get_db),
):
    email = normalize_email(email)
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.password_hash):
        return render(request, "login.html", {
            "next": safe_next(next),
            "error": "E-mail ou senha incorretos. Confira e tente novamente.",
            "demo_email": DEMO_EMAIL,
            "demo_password": DEMO_PASSWORD,
        }, status_code=400)
    request.session["uid"] = user.id
    return RedirectResponse(safe_next(next), status_code=303)


@app.get("/registrar")
def register_page(request: Request, db: Session = Depends(get_db)):
    if get_user(request, db):
        return RedirectResponse("/dashboard", status_code=303)
    return render(request, "register.html", {"error": None})


@app.post("/registrar")
def register_submit(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm: str = Form(...),
    db: Session = Depends(get_db),
):
    name = name.strip()
    email = normalize_email(email)
    error = None
    if len(name) < 2:
        error = "Digite seu nome."
    elif not valid_email(email):
        error = "Digite um e-mail válido."
    elif len(password) < 6:
        error = "A senha precisa ter pelo menos 6 caracteres."
    elif password != confirm:
        error = "As duas senhas precisam ser iguais."
    elif db.query(User).filter(User.email == email).first():
        error = "Este e-mail já está cadastrado. Tente entrar."
    if error:
        return render(request, "register.html", {"error": error, "name": name, "email": email}, status_code=400)
    user = User(name=name, email=email, password_hash=hash_password(password))
    db.add(user)
    db.commit()
    db.refresh(user)
    request.session["uid"] = user.id
    return RedirectResponse("/dashboard?boasvindas=1", status_code=303)


@app.post("/sair")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)


# ---------------------------------------------------------------------------
# Páginas principais
# ---------------------------------------------------------------------------
@app.get("/")
def home(request: Request):
    return RedirectResponse("/dashboard", status_code=303)


@app.get("/dashboard")
def dashboard(request: Request, track: str | None = None, boasvindas: int = 0, db: Session = Depends(get_db)):
    user, redirect = page_user(request, db)
    if redirect:
        return redirect
    track_slug = chosen_track(request, track)
    ctx = track_context(request, track_slug)
    stats = services.user_stats(db, user.id, track_slug)
    subjects = services.subject_progress(db, user.id, track_slug)
    areas = services.area_summary(db, user.id, ctx["track"])
    all_topics = services.topics_with_progress(db, user.id, track_slug)
    continue_topic, continue_progress = services.find_continue_topic(db, user.id, track_slug)
    qcounts = dict(
        services.active_questions(db)
        .with_entities(Question.subject_slug, func.count(Question.id))
        .group_by(Question.subject_slug)
        .all()
    )
    return render(request, "dashboard.html", {
        **ctx,
        "user": user,
        "stats": stats,
        "subjects": subjects,
        "areas": areas,
        "all_topics": all_topics,
        "continue_topic": continue_topic,
        "continue_status": services.topic_status(continue_progress),
        "qcounts": qcounts,
        "boasvindas": bool(boasvindas),
        "page": "dashboard",
    }, track=track_slug)


@app.get("/materia/{subject_slug}")
def subject_page(subject_slug: str, request: Request, db: Session = Depends(get_db)):
    user, redirect = page_user(request, db)
    if redirect:
        return redirect
    subject = curriculum.get_subject(subject_slug)
    if not subject:
        raise HTTPException(status_code=404, detail="Disciplina não encontrada")
    track_slug = subject["track_slug"]
    ctx = track_context(request, track_slug)
    progress = services.progress_map(db, user.id)
    topics = []
    for topic in subject["topics"]:
        p = progress.get(topic["slug"])
        topics.append({**topic, "status": services.topic_status(p), "progress": p})
    completed = sum(1 for t in topics if t["status"] == "concluido")
    videos = sum(1 for t in topics if t["progress"] and t["progress"].video_done)
    qcount = services.subject_question_count(db, subject_slug)
    attempts = (
        db.query(QuestionAttempt)
        .join(Question, Question.id == QuestionAttempt.question_id)
        .filter(QuestionAttempt.user_id == user.id, Question.subject_slug == subject_slug)
    )
    total_answers = attempts.count()
    correct = attempts.filter(QuestionAttempt.is_correct.is_(True)).count()
    return render(request, "subject.html", {
        **ctx,
        "user": user,
        "subject": subject,
        "topics": topics,
        "completed": completed,
        "videos": videos,
        "pct": round(completed / len(topics) * 100) if topics else 0,
        "qcount": qcount,
        "total_answers": total_answers,
        "correct": correct,
        "accuracy": round(correct / total_answers * 100) if total_answers else 0,
        "page": "dashboard",
    }, track=track_slug)


@app.get("/topico/{topic_slug}")
def topic_page(topic_slug: str, request: Request, db: Session = Depends(get_db)):
    user, redirect = page_user(request, db)
    if redirect:
        return redirect
    topic = curriculum.get_topic(topic_slug)
    if not topic:
        raise HTTPException(status_code=404, detail="Tópico não encontrado")
    subject = curriculum.get_subject(topic["subject_slug"])
    progress = services.touch_topic(db, user.id, topic_slug)
    video = services.video_for_topic(topic)
    questions, has_specific = services.topic_questions(db, user.id, topic)
    reviewed = services.review_ids(db, user.id)
    attempts = (
        db.query(QuestionAttempt)
        .join(Question, Question.id == QuestionAttempt.question_id)
        .filter(QuestionAttempt.user_id == user.id, Question.subject_slug == topic["subject_slug"])
    )
    total_answers = attempts.count()
    correct = attempts.filter(QuestionAttempt.is_correct.is_(True)).count()

    siblings = subject["topics"] if subject else [topic]
    idx = next((i for i, t in enumerate(siblings) if t["slug"] == topic_slug), 0)
    prev_topic = siblings[idx - 1] if idx > 0 else None
    next_topic = siblings[idx + 1] if idx + 1 < len(siblings) else None

    return render(request, "topic.html", {
        "user": user,
        "topic": topic,
        "subject": subject,
        "track_slug": topic["track_slug"],
        "track": curriculum.get_track(topic["track_slug"]),
        "tracks": curriculum.TRACKS,
        "progress": progress,
        "status": services.topic_status(progress),
        "video": video,
        "questions": questions,
        "has_specific": has_specific,
        "reviewed_ids": reviewed,
        "total_answers": total_answers,
        "correct": correct,
        "accuracy": round(correct / total_answers * 100) if total_answers else 0,
        "prev_topic": prev_topic,
        "next_topic": next_topic,
        "can_complete": progress.video_done and (total_answers > 0 or len(questions) == 0),
        "page": "dashboard",
    }, track=topic["track_slug"])


@app.get("/simulado")
def simulado_page(request: Request, track: str | None = None, area: str | None = None, db: Session = Depends(get_db)):
    user, redirect = page_user(request, db)
    if redirect:
        return redirect
    track_slug = chosen_track(request, track)
    ctx = track_context(request, track_slug)
    areas = ctx["track"]["areas"]
    counts = services.area_question_counts(db, track_slug)
    if not area:
        return render(request, "simulado.html", {
            **ctx,
            "user": user,
            "area": None,
            "areas": areas,
            "counts": counts,
            "questions": [],
            "page": "simulado",
        }, track=track_slug)
    area_obj = curriculum.get_area(track_slug, area)
    if area == "geral":
        area_obj = {"slug": "geral", "name": "Todas as áreas", "icon": "🎯", "topic_count": curriculum.topic_count(track_slug)}
    if not area_obj:
        raise HTTPException(status_code=404, detail="Área não encontrada")
    session_key = f"last_simulado:{track_slug}:{area}"
    previous = set(request.session.get(session_key) or [])
    questions = services.simulado_questions(
        db,
        user.id,
        track_slug,
        None if area == "geral" else area,
        10,
        exclude_ids=previous,
    )
    if questions:
        request.session[session_key] = [q.id for q in questions]
    return render(request, "simulado.html", {
        **ctx,
        "user": user,
        "area": area_obj,
        "areas": areas,
        "counts": counts,
        "questions": questions,
        "question_total": len(questions),
        "reviewed_ids": services.review_ids(db, user.id),
        "page": "simulado",
    }, track=track_slug)


@app.get("/revisar")
def review_page(request: Request, track: str | None = None, db: Session = Depends(get_db)):
    user, redirect = page_user(request, db)
    if redirect:
        return redirect
    track_slug = chosen_track(request, track)
    ctx = track_context(request, track_slug)
    questions = services.review_questions(db, user.id, 20, track_slug)
    return render(request, "review.html", {
        **ctx,
        "user": user,
        "questions": questions,
        "reviewed_ids": services.review_ids(db, user.id),
        "page": "revisar",
    }, track=track_slug)


@app.get("/perfil")
def profile_page(request: Request, db: Session = Depends(get_db)):
    user, redirect = page_user(request, db)
    if redirect:
        return redirect
    stats_ef = services.user_stats(db, user.id, "ef")
    stats_em = services.user_stats(db, user.id, "em")
    days = (
        db.query(func.count(StudyDay.id))
        .filter(StudyDay.user_id == user.id)
        .scalar()
    )
    return render(request, "perfil.html", {
        "user": user,
        "stats_ef": stats_ef,
        "stats_em": stats_em,
        "study_days": days,
        "tracks": curriculum.TRACKS,
        "track": curriculum.get_track("ef"),
        "track_slug": "ef",
        "page": "perfil",
    })


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------
def api_user(request: Request, db: Session) -> User:
    user = get_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Faça login para continuar.")
    return user


@app.get("/api/health")
def health(db: Session = Depends(get_db)):
    return {
        "status": "ok",
        "app": APP_NAME,
        "topics": curriculum.topic_count(),
        "questions": services.active_question_count(db),
        "bank": services.BANK_SOURCE,
    }


@app.get("/api/stats")
def api_stats(request: Request, track: str = "ef", db: Session = Depends(get_db)):
    user = api_user(request, db)
    if track not in ("ef", "em"):
        track = "ef"
    return services.user_stats(db, user.id, track)


@app.post("/api/progress/video")
async def mark_video(request: Request, db: Session = Depends(get_db)):
    user = api_user(request, db)
    data = await request.json()
    topic = curriculum.get_topic(str(data.get("topic_slug", "")))
    if not topic:
        raise HTTPException(status_code=404, detail="Tópico não encontrado.")
    done = bool(data.get("done", True))
    row = services.get_or_create_progress(db, user.id, topic["slug"])
    row.video_done = done
    row.last_viewed_at = datetime.utcnow()
    if not done:
        row.completed = False
        row.completed_at = None
    db.commit()
    services.record_study_day(db, user.id)
    stats = services.user_stats(db, user.id, topic["track_slug"])
    return {
        "ok": True,
        "status": services.topic_status(row),
        "video_done": row.video_done,
        "completed": row.completed,
        "stats": stats,
    }


@app.post("/api/progress/topic")
async def mark_topic(request: Request, db: Session = Depends(get_db)):
    user = api_user(request, db)
    data = await request.json()
    topic = curriculum.get_topic(str(data.get("topic_slug", "")))
    if not topic:
        raise HTTPException(status_code=404, detail="Tópico não encontrado.")
    done = bool(data.get("done", True))
    row = services.get_or_create_progress(db, user.id, topic["slug"])

    if done:
        if not row.video_done:
            return JSONResponse(
                {"ok": False, "detail": "Assista ou marque o vídeo como concluído primeiro."},
                status_code=400,
            )
        answers = (
            db.query(QuestionAttempt)
            .join(Question, Question.id == QuestionAttempt.question_id)
            .filter(
                QuestionAttempt.user_id == user.id,
                Question.subject_slug == topic["subject_slug"],
            )
            .count()
        )
        has_questions = services.active_questions(db).filter(Question.subject_slug == topic["subject_slug"]).count() > 0
        if has_questions and answers == 0:
            return JSONResponse(
                {"ok": False, "detail": "Responda pelo menos uma questão para concluir o tópico."},
                status_code=400,
            )
    row.completed = done
    row.completed_at = datetime.utcnow() if done else None
    row.last_viewed_at = datetime.utcnow()
    db.commit()
    if done:
        services.record_study_day(db, user.id)
    return {
        "ok": True,
        "status": services.topic_status(row),
        "completed": row.completed,
        "stats": services.user_stats(db, user.id, topic["track_slug"]),
    }


@app.post("/api/answer")
async def answer_question(request: Request, db: Session = Depends(get_db)):
    user = api_user(request, db)
    data = await request.json()
    try:
        question_id = int(data.get("question_id"))
        chosen = int(data.get("chosen"))
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Dados inválidos.")
    question = db.get(Question, question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Questão não encontrada.")
    if chosen not in range(len(question.options)):
        raise HTTPException(status_code=400, detail="Alternativa inválida.")
    correct = chosen == question.answer
    db.add(QuestionAttempt(
        user_id=user.id,
        question_id=question.id,
        chosen=chosen,
        is_correct=correct,
        context=str(data.get("context", "topico"))[:40],
    ))
    if not correct:
        # Errou? Já entra na fila de revisão automaticamente.
        services.ensure_review(db, user.id, question.id)
    db.commit()
    services.record_study_day(db, user.id)
    return {
        "ok": True,
        "correct": correct,
        "correct_index": question.answer,
        "explanation": question.explanation,
        "reviewed": question.id in services.review_ids(db, user.id),
        "stats": services.user_stats(db, user.id, question.subject_slug.split("-")[0]),
    }


@app.post("/api/simulado")
async def submit_simulado(request: Request, db: Session = Depends(get_db)):
    user = api_user(request, db)
    data = await request.json()
    ids = data.get("question_ids") or []
    answers = data.get("answers") or {}
    if not isinstance(ids, list):
        raise HTTPException(status_code=400, detail="Lista de questões inválida.")
    clean_ids = [int(i) for i in ids if str(i).isdigit()]
    ids = list(dict.fromkeys(clean_ids))[:50]
    questions = db.query(Question).filter(Question.id.in_(ids)).all() if ids else []
    by_id = {q.id: q for q in questions}
    results = []
    correct_count = 0
    answered_count = 0
    for qid in ids:
        question = by_id.get(qid)
        if not question:
            continue
        raw = answers.get(str(qid), answers.get(qid))
        chosen = int(raw) if str(raw).isdigit() else None
        is_correct = chosen is not None and chosen == question.answer
        if chosen is not None:
            answered_count += 1
            correct_count += 1 if is_correct else 0
            db.add(QuestionAttempt(
                user_id=user.id,
                question_id=question.id,
                chosen=chosen,
                is_correct=is_correct,
                context="simulado",
            ))
            if not is_correct:
                services.ensure_review(db, user.id, question.id)
        results.append({
            "id": question.id,
            "chosen": chosen,
            "correct_index": question.answer,
            "is_correct": is_correct,
            "explanation": question.explanation,
        })
    db.commit()
    if answered_count:
        services.record_study_day(db, user.id)
    return {
        "ok": True,
        "total": len(results),
        "answered": answered_count,
        "correct": correct_count,
        "score": round(correct_count / len(results) * 100) if results else 0,
        "results": results,
    }


@app.post("/api/review")
async def toggle_review(request: Request, db: Session = Depends(get_db)):
    user = api_user(request, db)
    data = await request.json()
    try:
        question_id = int(data.get("question_id"))
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Questão inválida.")
    question = db.get(Question, question_id)
    if not question or question.source == services.LEGACY_SOURCE:
        raise HTTPException(status_code=404, detail="Questão não encontrada.")
    marked = services.set_review(db, user.id, question_id, bool(data.get("marked", True)))
    return {
        "ok": True,
        "marked": marked,
        "review_count": services.user_stats(db, user.id, "ef")["review_count"],
    }


@app.post("/api/questions/import")
async def import_questions(request: Request, db: Session = Depends(get_db)):
    user = api_user(request, db)
    data = await request.json()
    items = data.get("questions")
    if not isinstance(items, list):
        raise HTTPException(status_code=400, detail="Envie uma lista em 'questions'.")
    added = skipped = 0
    errors = []
    subjects = {s["slug"] for s in curriculum.all_subjects()}
    for index, item in enumerate(items, start=1):
        try:
            subject = str(item.get("subject_slug", "")).strip()
            prompt = str(item.get("prompt", "")).strip()
            options = [str(o).strip() for o in item.get("options", [])]
            answer = int(item.get("answer"))
            explanation = str(item.get("explanation", "")).strip()
            topic_slug = item.get("topic_slug")
            if subject not in subjects:
                raise ValueError("subject_slug não existe no currículo")
            if len(options) not in (4, 5) or any(not o for o in options):
                raise ValueError("a questão precisa de 4 ou 5 alternativas preenchidas")
            if answer not in range(len(options)):
                raise ValueError("answer deve ser o índice da alternativa correta")
            if not prompt or not explanation:
                raise ValueError("prompt e explanation são obrigatórios")
            fp = services.fingerprint(prompt, options)
            if db.query(Question).filter(Question.fingerprint == fp).first():
                skipped += 1
                continue
            db.add(Question(
                subject_slug=subject,
                topic_slug=topic_slug,
                prompt=prompt,
                options=options,
                answer=answer,
                explanation=explanation,
                source=str(item.get("source", "Importada")),
                fingerprint=fp,
            ))
            db.commit()
            added += 1
        except Exception as exc:
            db.rollback()
            errors.append({"item": index, "error": str(exc)})
    return {"ok": True, "added": added, "skipped": skipped, "errors": errors}


@app.get("/api/questions/subject/{subject_slug}")
def api_questions_subject(subject_slug: str, request: Request, limit: int = 20, db: Session = Depends(get_db)):
    user = api_user(request, db)
    subject = curriculum.get_subject(subject_slug)
    if not subject:
        raise HTTPException(status_code=404, detail="Disciplina não encontrada")
    limit = max(1, min(limit, 50))
    rows = services.subject_questions(db, user.id, subject_slug, limit)
    # Não enviamos o gabarito; o front usa /api/answer.
    return [services.shuffle_question_for_display(q) for q in rows]


# ---------------------------------------------------------------------------
# Erros
# ---------------------------------------------------------------------------
from starlette.exceptions import HTTPException as StarletteHTTPException


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404 and not request.url.path.startswith("/api/"):
        return templates.TemplateResponse(request, "erro.html", {
            "request": request,
            "code": 404,
            "message": exc.detail or "Página não encontrada",
            "app_name": APP_NAME,
            "current_year": date.today().year,
        }, status_code=404)
    return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)
