# -*- coding: utf-8 -*-
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

APP_NAME = "CESEC Estudos"
SECRET_KEY = os.getenv("SECRET_KEY", "troque-esta-chave-em-producao")
_raw_db = os.getenv("DATABASE_URL", f"sqlite:///{(BASE_DIR / 'cesec.db').as_posix()}")
# Render/Neon ?s vezes fornecem postgres://; SQLAlchemy+psycopg esperam postgresql+psycopg://
if _raw_db.startswith("postgres://"):
    _raw_db = _raw_db.replace("postgres://", "postgresql+psycopg://", 1)
elif _raw_db.startswith("postgresql://") and "+" not in _raw_db.split("://", 1)[0]:
    _raw_db = _raw_db.replace("postgresql://", "postgresql+psycopg://", 1)
DATABASE_URL = _raw_db
# Em hospedagem https (Render), o cookie de sess?o deve ser Secure.
_default_https = "true" if os.getenv("RENDER") or os.getenv("VERCEL") else "false"
SESSION_HTTPS_ONLY = os.getenv("SESSION_HTTPS_ONLY", _default_https).lower() == "true"
DEMO_EMAIL = os.getenv("DEMO_EMAIL", "aluna@cesec.local")
DEMO_PASSWORD = os.getenv("DEMO_PASSWORD", "estudar123")
DEMO_NAME = os.getenv("DEMO_NAME", "Aluna CESEC")
VIDEOS_FILE = BASE_DIR / "data" / "videos.json"
