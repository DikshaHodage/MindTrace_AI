"""Loads optional ML models and exposes a uniform prediction interface.

Layers (see the blueprint's hybrid strategy):
  Level 2 - TF-IDF + scikit-learn baseline   -> models/baseline/*.joblib
  Level 3 - fine-tuned transformer (Colab)   -> models/technique_transformer/
          - pretrained HF emotion model      -> downloaded when ENABLE_TRANSFORMERS=1

Every layer is optional. If a model or library is missing the registry records
why, and the analyzer falls back to the rule-based layer. Nothing here can
crash the application.
"""

from __future__ import annotations

import json
import logging
import threading
from pathlib import Path
from typing import Optional

from app.utils.config import EMOTION_MODEL, ENABLE_TRANSFORMERS, MODELS_DIR

log = logging.getLogger("mindtrace.models")


class ModelRegistry:
    def __init__(self, models_dir: Path = MODELS_DIR):
        self.models_dir = Path(models_dir)
        self.technique_baseline = None  # {"pipeline", "labels", "thresholds"}
        self.intent_baseline = None  # {"pipeline", "labels"}
        self.technique_transformer = None  # {"tokenizer", "model", "labels"}
        self.emotion_transformer = None  # HF text-classification pipeline
        self.baseline_metrics: Optional[dict] = None
        self.transformer_metrics: Optional[dict] = None
        self.status: dict[str, str] = {}
        self._lock = threading.Lock()
        self._loaded = False

    # ------------------------------------------------------------------ loading
    def load(self) -> None:
        with self._lock:
            if self._loaded:
                return
            self._load_baseline()
            if ENABLE_TRANSFORMERS != "0":
                self._load_technique_transformer()
            else:
                self.status["technique_transformer"] = "disabled (MINDTRACE_ENABLE_TRANSFORMERS=0)"
            if ENABLE_TRANSFORMERS == "1":
                self._load_emotion_transformer()
            else:
                self.status["emotion_transformer"] = "not enabled (set MINDTRACE_ENABLE_TRANSFORMERS=1)"
            self._loaded = True

    def _load_baseline(self) -> None:
        base = self.models_dir / "baseline"
        try:
            import joblib  # noqa: WPS433

            tech_path, intent_path = base / "technique_clf.joblib", base / "intent_clf.joblib"
            if tech_path.exists():
                self.technique_baseline = joblib.load(tech_path)
                self.status["technique_baseline"] = "loaded"
            else:
                self.status["technique_baseline"] = "not trained (run: python -m app.ml.train)"
            if intent_path.exists():
                self.intent_baseline = joblib.load(intent_path)
                self.status["intent_baseline"] = "loaded"
            else:
                self.status["intent_baseline"] = "not trained (run: python -m app.ml.train)"
            metrics = base / "metrics.json"
            if metrics.exists():
                self.baseline_metrics = json.loads(metrics.read_text(encoding="utf-8"))
        except Exception as exc:  # pragma: no cover - defensive
            log.warning("Baseline models unavailable: %s", exc)
            self.status["technique_baseline"] = self.status["intent_baseline"] = f"error: {exc}"

    def _load_technique_transformer(self) -> None:
        path = self.models_dir / "technique_transformer"
        if not (path / "config.json").exists():
            self.status["technique_transformer"] = "not found (optional: train with the Colab notebook)"
            return
        try:
            import torch  # noqa: F401
            from transformers import AutoModelForSequenceClassification, AutoTokenizer

            tokenizer = AutoTokenizer.from_pretrained(path)
            model = AutoModelForSequenceClassification.from_pretrained(path)
            model.eval()
            labels = [model.config.id2label[i] for i in range(model.config.num_labels)]
            self.technique_transformer = {"tokenizer": tokenizer, "model": model, "labels": labels}
            metrics = path / "metrics.json"
            if metrics.exists():
                self.transformer_metrics = json.loads(metrics.read_text(encoding="utf-8"))
            self.status["technique_transformer"] = "loaded"
        except ImportError:
            self.status["technique_transformer"] = "model found but torch/transformers not installed (pip install -r requirements-ml.txt)"
        except Exception as exc:
            log.warning("Technique transformer failed to load: %s", exc)
            self.status["technique_transformer"] = f"error: {exc}"

    def _load_emotion_transformer(self) -> None:
        try:
            from transformers import pipeline

            self.emotion_transformer = pipeline("text-classification", model=EMOTION_MODEL, top_k=None, truncation=True)
            self.status["emotion_transformer"] = f"loaded ({EMOTION_MODEL})"
        except ImportError:
            self.status["emotion_transformer"] = "torch/transformers not installed (pip install -r requirements-ml.txt)"
        except Exception as exc:
            log.warning("Emotion transformer failed to load: %s", exc)
            self.status["emotion_transformer"] = f"error: {exc}"

    # -------------------------------------------------------------- prediction
    def predict_techniques(self, text: str) -> tuple[Optional[dict[str, float]], Optional[str]]:
        """Return ({technique_id: probability}, source) from the best available model."""
        if self.technique_transformer is not None:
            try:
                import torch

                tt = self.technique_transformer
                enc = tt["tokenizer"](text, truncation=True, max_length=256, return_tensors="pt")
                with torch.no_grad():
                    probs = torch.sigmoid(tt["model"](**enc).logits)[0].tolist()
                return dict(zip(tt["labels"], probs)), "transformer"
            except Exception as exc:  # pragma: no cover
                log.warning("Transformer inference failed, using baseline: %s", exc)
        if self.technique_baseline is not None:
            try:
                pipe, labels = self.technique_baseline["pipeline"], self.technique_baseline["labels"]
                probs = pipe.predict_proba([text])[0]
                return dict(zip(labels, (float(p) for p in probs))), "tfidf-baseline"
            except Exception as exc:  # pragma: no cover
                log.warning("Baseline technique inference failed: %s", exc)
        return None, None

    def predict_intent(self, text: str) -> Optional[dict[str, float]]:
        if self.intent_baseline is None:
            return None
        try:
            pipe, labels = self.intent_baseline["pipeline"], self.intent_baseline["labels"]
            probs = pipe.predict_proba([text])[0]
            return dict(zip(labels, (float(p) for p in probs)))
        except Exception as exc:  # pragma: no cover
            log.warning("Baseline intent inference failed: %s", exc)
            return None

    def predict_emotion(self, text: str) -> Optional[dict[str, float]]:
        if self.emotion_transformer is None:
            return None
        try:
            out = self.emotion_transformer(text[:2000])
            rows = out[0] if out and isinstance(out[0], list) else out
            return {r["label"].lower(): float(r["score"]) for r in rows}
        except Exception as exc:  # pragma: no cover
            log.warning("Emotion transformer inference failed: %s", exc)
            return None

    def info(self) -> dict:
        return {
            "status": dict(self.status),
            "baseline_metrics": self.baseline_metrics,
            "transformer_metrics": self.transformer_metrics,
        }


registry = ModelRegistry()
