from __future__ import annotations

import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_DIR = BACKEND_DIR.parent


def _load_dotenv() -> None:
    """Minimal .env loader (no extra dependency). Real env vars take precedence."""
    for candidate in (BACKEND_DIR / ".env", PROJECT_DIR / ".env"):
        if not candidate.exists():
            continue
        for line in candidate.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_dotenv()


def _path(env: str, default: Path) -> Path:
    value = os.getenv(env)
    p = Path(value) if value else default
    return p if p.is_absolute() else (PROJECT_DIR / p).resolve()


MODELS_DIR = _path("MINDTRACE_MODELS_DIR", PROJECT_DIR / "models")
DATA_DIR = _path("MINDTRACE_DATA_DIR", PROJECT_DIR / "data")
DB_PATH = _path("MINDTRACE_DB_PATH", BACKEND_DIR / "mindtrace.db")

# "auto": use a fine-tuned transformer from models/ if present and libraries are installed.
# "1": additionally load the pretrained Hugging Face emotion model (downloads on first run).
# "0": never load transformers (fastest, most reliable for demos).
ENABLE_TRANSFORMERS = os.getenv("MINDTRACE_ENABLE_TRANSFORMERS", "auto").strip().lower()
EMOTION_MODEL = os.getenv("MINDTRACE_EMOTION_MODEL", "j-hartmann/emotion-english-distilroberta-base")
ENABLE_SPACY = os.getenv("MINDTRACE_ENABLE_SPACY", "auto").strip().lower()

CORS_ORIGINS = [o.strip() for o in os.getenv(
    "MINDTRACE_CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174,http://localhost:4173,http://127.0.0.1:4173,http://localhost:3000,http://127.0.0.1:3000"
).split(",") if o.strip()]
