# -*- coding: utf-8 -*-
"""Regras de negócio: progresso, estatísticas, vídeos e questões."""

from __future__ import annotations

import hashlib
import json
import random
import re
from datetime import date, datetime, timedelta
from urllib.parse import quote_plus

from sqlalchemy import func
from sqlalchemy.orm import Session

from . import curriculum
from .config import DEMO_EMAIL, DEMO_NAME, DEMO_PASSWORD, VIDEOS_FILE
from .models import Question, QuestionAttempt, StudyDay, TopicProgress, User

_VIDEO_CACHE: dict | None = None


# ---------------------------------------------------------------------------
# Seed
# ---------------------------------------------------------------------------
def fingerprint(prompt: str, options: list[str]) -> str:
    raw = re.sub(r"\s+", " ", prompt.strip().lower()) + "|" + "|".join(
        re.sub(r"\s+", " ", str(o).strip().lower()) for o in options
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:32]


def seed_questions(db: Session) -> int:
    from .questions_data import QUESTIONS

    existing = {row[0] for row in db.query(Question.fingerprint).all()}
    added = 0
    for item in QUESTIONS:
        fp = fingerprint(item["prompt"], item["options"])
        if fp in existing:
            continue
        db.add(
            Question(
                subject_slug=item["subject_slug"],
                topic_slug=item.get("topic_slug"),
                prompt=item["prompt"],
                options=item["options"],
                answer=item["answer"],
                explanation=item["explanation"],
                source=item.get("source", "Banco CESEC"),
                fingerprint=fp,
            )
        )
        existing.add(fp)
        added += 1
    if added:
        db.commit()
    return added


def seed_demo_user(db: Session) -> None:
    from .auth import hash_password

    if db.query(User).filter(User.email == DEMO_EMAIL).first():
        return
    db.add(User(name=DEMO_NAME, email=DEMO_EMAIL, password_hash=hash_password(DEMO_PASSWORD)))
    db.commit()


# ---------------------------------------------------------------------------
# Progresso e estatísticas
# ---------------------------------------------------------------------------
def get_or_create_progress(db: Session, user_id: int, topic_slug: str) -> TopicProgress:
    row = (
        db.query(TopicProgress)
        .filter(TopicProgress.user_id == user_id, TopicProgress.topic_slug == topic_slug)
        .first()
    )
    if not row:
        row = TopicProgress(user_id=user_id, topic_slug=topic_slug)
        db.add(row)
        db.commit()
        db.refresh(row)
    return row


def touch_topic(db: Session, user_id: int, topic_slug: str) -> TopicProgress:
    row = get_or_create_progress(db, user_id, topic_slug)
    row.last_viewed_at = datetime.utcnow()
    db.commit()
    return row


def progress_map(db: Session, user_id: int) -> dict[str, TopicProgress]:
    rows = db.query(TopicProgress).filter(TopicProgress.user_id == user_id).all()
    return {row.topic_slug: row for row in rows}


def record_study_day(db: Session, user_id: int) -> None:
    today = date.today()
    exists = (
        db.query(StudyDay)
        .filter(StudyDay.user_id == user_id, StudyDay.day == today)
        .first()
    )
    if not exists:
        db.add(StudyDay(user_id=user_id, day=today))
        db.commit()


def calculate_streak(days: set[date]) -> int:
    if not days:
        return 0
    cursor = date.today()
    if cursor not in days:
        cursor -= timedelta(days=1)
    streak = 0
    while cursor in days:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def user_stats(db: Session, user_id: int, track_slug: str | None = None) -> dict:
    track_topics = {t["slug"] for t in curriculum.all_topics(track_slug)}
    progress = progress_map(db, user_id)
    relevant = [p for slug, p in progress.items() if slug in track_topics]

    completed = sum(1 for p in relevant if p.completed)
    videos = sum(1 for p in relevant if p.video_done)
    total = len(track_topics)
    overall = round(completed / total * 100) if total else 0

    attempts_q = db.query(QuestionAttempt).filter(QuestionAttempt.user_id == user_id)
    total_answers = attempts_q.count()
    correct_answers = attempts_q.filter(QuestionAttempt.is_correct.is_(True)).count()
    accuracy = round(correct_answers / total_answers * 100) if total_answers else 0

    days = {d[0] for d in db.query(StudyDay.day).filter(StudyDay.user_id == user_id).all()}
    streak = calculate_streak(days)

    return {
        "total_topics": total,
        "completed": completed,
        "videos": videos,
        "answers": total_answers,
        "correct": correct_answers,
        "accuracy": accuracy,
        "streak": streak,
        "overall": overall,
        "pending": total - completed,
        "study_days": len(days),
    }


def subject_progress(db: Session, user_id: int, track_slug: str) -> list[dict]:
    progress = progress_map(db, user_id)
    qcounts = dict(
        db.query(Question.subject_slug, func.count(Question.id))
        .group_by(Question.subject_slug)
        .all()
    )
    result = []
    for subject in curriculum.all_subjects(track_slug):
        slugs = [t["slug"] for t in subject["topics"]]
        rows = [progress[s] for s in slugs if s in progress]
        completed = sum(1 for r in rows if r.completed)
        videos = sum(1 for r in rows if r.video_done)
        started = sum(1 for r in rows if r.video_done or r.completed)
        total = len(slugs)
        result.append({
            **subject,
            "completed": completed,
            "videos": videos,
            "started": started,
            "total": total,
            "pct": round(completed / total * 100) if total else 0,
            "question_count": qcounts.get(subject["slug"], 0),
        })
    return result


def area_summary(db: Session, user_id: int, track: dict) -> list[dict]:
    progress = progress_map(db, user_id)
    result = []
    for area in track["areas"]:
        slugs = [
            t["slug"] for s in area["subjects"] for t in s["topics"]
        ]
        rows = [progress[s] for s in slugs if s in progress]
        completed = sum(1 for r in rows if r.completed)
        result.append({
            "slug": area["slug"],
            "name": area["name"],
            "icon": area["icon"],
            "total": len(slugs),
            "completed": completed,
            "pct": round(completed / len(slugs) * 100) if slugs else 0,
        })
    return result


def find_continue_topic(db: Session, user_id: int, track_slug: str):
    topics = list(curriculum.all_topics(track_slug))
    by_slug = {t["slug"]: t for t in topics}
    rows = (
        db.query(TopicProgress)
        .filter(TopicProgress.user_id == user_id, TopicProgress.completed.is_(False))
        .order_by(TopicProgress.last_viewed_at.desc())
        .limit(50)
        .all()
    )
    for row in rows:
        if row.topic_slug in by_slug:
            return by_slug[row.topic_slug], row
    for topic in topics:
        return topic, None
    return None, None


def topic_status(progress: TopicProgress | None) -> str:
    if progress and progress.completed:
        return "concluido"
    if progress and (progress.video_done or progress.last_viewed_at):
        return "andamento"
    return "pendente"


def topics_with_progress(db: Session, user_id: int, track_slug: str) -> list[dict]:
    progress = progress_map(db, user_id)
    result = []
    for topic in curriculum.all_topics(track_slug):
        p = progress.get(topic["slug"])
        result.append({**topic, "status": topic_status(p), "progress": p})
    return result


# ---------------------------------------------------------------------------
# Vídeos
# ---------------------------------------------------------------------------
def load_videos(force: bool = False) -> dict:
    global _VIDEO_CACHE
    if _VIDEO_CACHE is not None and not force:
        return _VIDEO_CACHE
    data = {}
    if VIDEOS_FILE.exists():
        try:
            data = json.loads(VIDEOS_FILE.read_text(encoding="utf-8"))
        except Exception:
            data = {}
    _VIDEO_CACHE = data
    return data


def video_for_topic(topic: dict) -> dict:
    data = load_videos()
    video = data.get(topic["slug"]) or {}
    search_url = "https://www.youtube.com/results?search_query=" + quote_plus(
        f"{topic['query']} aula completa"
    )
    if video.get("id"):
        return {
            "kind": "video",
            "id": video["id"],
            "title": video.get("title", topic["name"]),
            "channel": video.get("channel", "YouTube"),
            "duration": format_duration(video.get("duration")),
            "url": video.get("url") or f"https://www.youtube.com/watch?v={video['id']}",
            "thumb": video.get("thumb") or f"https://i.ytimg.com/vi/{video['id']}/hqdefault.jpg",
            "search_url": search_url,
        }
    return {
        "kind": "search",
        "id": None,
        "title": f"Procurar aula: {topic['name']}",
        "channel": "Busca otimizada no YouTube",
        "duration": "",
        "url": search_url,
        "thumb": None,
        "search_url": search_url,
    }


def format_duration(seconds) -> str:
    try:
        seconds = int(seconds)
    except Exception:
        return ""
    if seconds <= 0:
        return ""
    h, rest = divmod(seconds, 3600)
    m, s = divmod(rest, 60)
    if h:
        return f"{h}h {m:02d}min"
    return f"{m}min"


# ---------------------------------------------------------------------------
# Questões
# ---------------------------------------------------------------------------
def topic_questions(db: Session, topic: dict, limit: int = 8) -> tuple[list[Question], bool]:
    specific = (
        db.query(Question)
        .filter(Question.topic_slug == topic["slug"])
        .order_by(Question.id)
        .all()
    )
    selected = list(specific[:limit])
    used = {q.id for q in selected}
    if len(selected) < limit:
        extras = (
            db.query(Question)
            .filter(
                Question.subject_slug == topic["subject_slug"],
                ~Question.id.in_(used) if used else True,
            )
            .order_by(func.random())
            .limit(limit - len(selected))
            .all()
        )
        selected.extend(extras)
    return selected, bool(specific)


def subject_question_count(db: Session, subject_slug: str) -> int:
    return db.query(Question).filter(Question.subject_slug == subject_slug).count()


def simulado_questions(db: Session, track_slug: str, area_slug: str | None, limit: int = 10) -> list[Question]:
    track = curriculum.get_track(track_slug)
    if not track:
        return []
    subjects = []
    if area_slug:
        area = curriculum.get_area(track_slug, area_slug)
        if not area:
            return []
        subjects = [s["slug"] for s in area["subjects"]]
    else:
        subjects = [s["slug"] for s in curriculum.all_subjects(track_slug)]
    return (
        db.query(Question)
        .filter(Question.subject_slug.in_(subjects))
        .order_by(func.random())
        .limit(limit)
        .all()
    )


def area_question_counts(db: Session, track_slug: str) -> dict:
    track = curriculum.get_track(track_slug)
    result = {}
    if not track:
        return result
    for area in track["areas"]:
        slugs = [s["slug"] for s in area["subjects"]]
        result[area["slug"]] = (
            db.query(Question).filter(Question.subject_slug.in_(slugs)).count()
        )
    return result


def random_question_ids(db: Session, subject_slug: str, limit: int = 3) -> list[int]:
    rows = (
        db.query(Question.id)
        .filter(Question.subject_slug == subject_slug)
        .order_by(func.random())
        .limit(limit)
        .all()
    )
    return [r[0] for r in rows]


def shuffle_question_for_display(question: Question) -> dict:
    """Mantém as alternativas na ordem original; a interface não revela o gabarito."""
    return {
        "id": question.id,
        "prompt": question.prompt,
        "options": list(question.options),
    }
