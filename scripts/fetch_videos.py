# -*- coding: utf-8 -*-
"""Busca vídeos reais e curtos no YouTube para os tópicos do CESEC.

- Usa a busca pública do YouTube via yt-dlp (não inventa IDs).
- Valida cada vídeo pelo endpoint oEmbed do YouTube.
- Salva tudo em data/videos.json.
- Se um tópico não tiver vídeo adequado, o app usa automaticamente um link
  de busca otimizada (nunca um ID falso).

Exemplos:
    .venv\\Scripts\\python scripts\\fetch_videos.py --limit 10
    .venv\\Scripts\\python scripts\\fetch_videos.py --track ef --workers 3
    .venv\\Scripts\\python scripts\\fetch_videos.py --only ef-portugues-04
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

from app import curriculum  # noqa: E402
from app.config import VIDEOS_FILE  # noqa: E402

PREFERRED_CHANNELS = [
    "brasil escola",
    "toda matéria",
    "toda materia",
    "professor noslen",
    "noslen",
    "gis com giz",
    "débora aladim",
    "debora aladim",
    "descomplica",
    "khan academy",
    "professora angela",
    "sandro curió",
    "sandro curio",
    "biologia total",
    "quer que eu desenhe",
    "marcelão da matemática",
    "marcelao da matematica",
    "professor ferretto",
    "ferretto",
    "me salva",
    "educa mais brasil",
    "português com letícia",
    "portugues com leticia",
    "história com prof.",
    "geografia com",
    "química com prof.",
    "física com",
]

_lock = threading.Lock()


def log(*args):
    with _lock:
        print(*args, flush=True)


def save_videos(data: dict):
    VIDEOS_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = VIDEOS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(VIDEOS_FILE)


def validate_video(video_id: str) -> dict | None:
    url = "https://www.youtube.com/oembed?url=" + urllib.parse.quote(
        f"https://www.youtube.com/watch?v={video_id}", safe=""
    ) + "&format=json"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if data.get("title") and data.get("author_name"):
            return data
    except Exception:
        return None
    return None


def score_candidate(entry: dict, min_duration: int, max_duration: int) -> float:
    duration = entry.get("duration")
    try:
        duration = int(duration)
    except (TypeError, ValueError):
        return -1
    if duration < min_duration or duration > max_duration:
        return -1
    title = (entry.get("title") or "").lower()
    channel = (entry.get("channel") or entry.get("uploader") or "").lower()
    if "shorts" in title or "#short" in title:
        return -1
    if entry.get("is_live") or entry.get("live_status") == "is_live":
        return -1
    score = 0.0
    if any(name in channel for name in PREFERRED_CHANNELS):
        score += 30
    if 300 <= duration <= 900:
        score += 8
    elif duration <= 1200:
        score += 3
    if "aula" in title:
        score += 3
    if "resumo" in title or "resumão" in title:
        score += 2
    views = entry.get("view_count")
    if isinstance(views, (int, float)) and views > 0:
        score += min(math.log10(views), 6)
    return score


def search_topic(topic: dict, min_duration: int, max_duration: int, retries: int = 2) -> dict | None:
    base_query = topic["query"].strip()
    if not base_query.lower().endswith("aula"):
        base_query += " aula"
    query = f"ytsearch5:{base_query}"
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            import yt_dlp

            opts = {
                "quiet": True,
                "no_warnings": True,
                "extract_flat": True,
                "skip_download": True,
                "noplaylist": True,
                "socket_timeout": 20,
                "retries": 1,
                "ignoreerrors": True,
            }
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(query, download=False)
            entries = (info or {}).get("entries") or []
            ranked = sorted(
                ((score_candidate(e, min_duration, max_duration), e) for e in entries),
                key=lambda pair: pair[0],
                reverse=True,
            )
            for score, entry in ranked:
                if score < 0:
                    continue
                vid = entry.get("id")
                if not vid:
                    continue
                meta = validate_video(vid)
                if not meta:
                    continue
                return {
                    "id": vid,
                    "title": meta.get("title") or entry.get("title"),
                    "channel": meta.get("author_name") or entry.get("channel") or "",
                    "duration": entry.get("duration"),
                    "url": f"https://www.youtube.com/watch?v={vid}",
                    "thumb": meta.get("thumbnail_url") or f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                    "query": topic["query"],
                    "verified_at": time.strftime("%Y-%m-%d"),
                }
            return None
        except Exception as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(1.2 * attempt + random.random())
    log(f"  ! falhou: {topic['slug']} ({last_error})")
    return None


def main():
    parser = argparse.ArgumentParser(description="Busca vídeos reais para os tópicos do CESEC")
    parser.add_argument("--track", choices=["ef", "em"], default=None)
    parser.add_argument("--limit", type=int, default=0, help="Máximo de tópicos a processar")
    parser.add_argument("--only", default=None, help="Processa apenas um slug de tópico")
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--redo", action="store_true", help="Refaz mesmo os tópicos que já têm vídeo")
    parser.add_argument("--min-duration", type=int, default=240, help="Duração mínima em segundos")
    parser.add_argument("--max-duration", type=int, default=1500, help="Duração máxima em segundos")
    args = parser.parse_args()

    VIDEOS_FILE.parent.mkdir(parents=True, exist_ok=True)
    data = {}
    if VIDEOS_FILE.exists():
        try:
            data = json.loads(VIDEOS_FILE.read_text(encoding="utf-8"))
        except Exception:
            data = {}

    topics = list(curriculum.all_topics(args.track))
    if args.only:
        topics = [t for t in topics if t["slug"] == args.only]
    if not args.redo:
        topics = [t for t in topics if t["slug"] not in data]
    if args.limit:
        topics = topics[: args.limit]

    if not topics:
        log("Nada para processar. Todos os tópicos filtrados já têm vídeo.")
        log(f"Arquivo: {VIDEOS_FILE}")
        return

    log(f"Buscando vídeos para {len(topics)} tópico(s) com {args.workers} worker(s)...")
    log("Isso pode levar alguns minutos. O progresso é salvo a cada vídeo validado.")
    done = 0
    found = 0
    start = time.time()

    from concurrent.futures import ThreadPoolExecutor, as_completed

    def work(topic):
        return topic, search_topic(topic, args.min_duration, args.max_duration)

    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = [pool.submit(work, t) for t in topics]
        for future in as_completed(futures):
            topic, result = future.result()
            done += 1
            if result:
                with _lock:
                    data[topic["slug"]] = result
                    save_videos(data)
                found += 1
                log(f"[{done}/{len(topics)}] ✓ {topic['name'][:55]} -> {result['channel']} ({result['duration']}s)")
            else:
                log(f"[{done}/{len(topics)}] · sem vídeo validado: {topic['name'][:65]}")
            if done % 15 == 0:
                log(f"  ... {done} processados · {found} vídeos válidos · {int(time.time()-start)}s")

    log("")
    log(f"Concluído: {found} vídeo(s) validado(s) de {len(topics)} tópico(s).")
    log(f"Arquivo salvo em: {VIDEOS_FILE}")
    log("Reinicie o servidor para carregar os vídeos novos.")


if __name__ == "__main__":
    main()
