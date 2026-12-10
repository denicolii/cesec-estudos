# -*- coding: utf-8 -*-
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

APP_NAME = "CESEC Estudos"
SECRET_KEY = os.getenv("SECRET_KEY", "troque-esta-chave-em-producao")
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{(BASE_DIR / 'cesec.db').as_posix()}")
SESSION_HTTPS_ONLY = os.getenv("SESSION_HTTPS_ONLY", "false").lower() == "true"
DEMO_EMAIL = os.getenv("DEMO_EMAIL", "aluna@cesec.local")
DEMO_PASSWORD = os.getenv("DEMO_PASSWORD", "estudar123")
DEMO_NAME = os.getenv("DEMO_NAME", "Aluna CESEC")
VIDEOS_FILE = BASE_DIR / "data" / "videos.json"
