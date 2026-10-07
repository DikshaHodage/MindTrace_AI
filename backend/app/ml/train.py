"""Train the Level-2 baseline (TF-IDF + logistic regression) and evaluate the system.

Run from backend/:
    python -m app.ml.train

Outputs (models/baseline/):
    technique_clf.joblib  - multi-label technique classifier
    intent_clf.joblib     - intent classifier
    metrics.json          - measured metrics (synthetic test split + hand-labeled curated set)

All numbers written to metrics.json are measured by this script. The synthetic
split only shows how well the model learned the generator's phrase banks; the
curated set (hand-written, 40 messages) is the more honest, though tiny, check.
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
from datetime import datetime, timezone

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import MultiLabelBinarizer

from app.data.techniques import TECHNIQUE_IDS
from app.utils.config import DATA_DIR, MODELS_DIR, PROJECT_DIR

SYNTHETIC = DATA_DIR / "processed" / "mindtrace_synthetic.csv"
CURATED = DATA_DIR / "sample" / "curated_eval.csv"
OUT = MODELS_DIR / "baseline"
LEVELS = ["LOW", "MODERATE", "ELEVATED", "HIGH", "CRITICAL"]


def read_csv(path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def split_labels(s: str) -> list[str]:
    return [x for x in (s or "").split("|") if x]


def features() -> FeatureUnion:
    return FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, lowercase=True)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3, sublinear_tf=True, max_features=40000)),
    ])


def multilabel_scores(y_true: np.ndarray, y_pred: np.ndarray, labels: list[str]) -> dict:
    per_label = {}
    for i, lab in enumerate(labels):
        if y_true[:, i].sum() == 0 and y_pred[:, i].sum() == 0:
            continue
        per_label[lab] = {
            "precision": round(float(precision_score(y_true[:, i], y_pred[:, i], zero_division=0)), 3),
            "recall": round(float(recall_score(y_true[:, i], y_pred[:, i], zero_division=0)), 3),
            "f1": round(float(f1_score(y_true[:, i], y_pred[:, i], zero_division=0)), 3),
            "support": int(y_true[:, i].sum()),
        }
    return {
        "micro_f1": round(float(f1_score(y_true, y_pred, average="micro", zero_division=0)), 3),
        "macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 3),
        "micro_precision": round(float(precision_score(y_true, y_pred, average="micro", zero_division=0)), 3),
        "micro_recall": round(float(recall_score(y_true, y_pred, average="micro", zero_division=0)), 3),
        "per_label": per_label,
    }


def evaluate_curated(tech_pipe, intent_pipe, mlb: MultiLabelBinarizer) -> dict:
    """Compare rules-only, model-only and the full hybrid system on hand-labeled messages."""
    from app.ml.model_registry import registry
    from app.services.analyzer import analyze_text
    from app.services.manipulation import DETECTION_THRESHOLD, detect_techniques
    from app.services.preprocess import preprocess
    from app.services.signals import analyze_signals

    rows = read_csv(CURATED)
    texts = [r["text"] for r in rows]
    y_true = mlb.transform([split_labels(r["technique_labels"]) for r in rows])
    labels = list(mlb.classes_)

    # model only
    proba = tech_pipe.predict_proba(texts)
    y_model = (proba >= 0.5).astype(int)

    # rules only
    y_rules = np.zeros_like(y_true)
    for i, t in enumerate(texts):
        doc = preprocess(t)
        _, metrics = analyze_signals(doc)
        for d in detect_techniques(doc, metrics, None, None):
            if d["confidence"] >= DETECTION_THRESHOLD:
                y_rules[i, labels.index(d["id"])] = 1

    # full hybrid system (uses the freshly trained models)
    registry._loaded = False
    registry.load()
    y_hybrid = np.zeros_like(y_true)
    intent_hits = action_hits = level_exact = level_within_one = 0
    benign_total = benign_low = 0
    per_message = []
    for i, (t, r) in enumerate(zip(texts, rows)):
        res = analyze_text(t)
        for d in res["techniques"]:
            y_hybrid[i, labels.index(d["id"])] = 1
        intent_hits += res["intent"]["primary"] == r["intent"]
        action_hits += res["target_action"]["action"] == r["target_action"]
        diff = abs(LEVELS.index(res["risk"]["level"]) - LEVELS.index(r["risk_level"]))
        level_exact += diff == 0
        level_within_one += diff <= 1
        if r["risk_level"] == "LOW":
            benign_total += 1
            benign_low += res["risk"]["level"] == "LOW"
        per_message.append({
            "text": t[:80], "expected_level": r["risk_level"], "predicted_level": res["risk"]["level"], "score": res["risk"]["score"],
            "expected_techniques": split_labels(r["technique_labels"]), "predicted_techniques": [d["id"] for d in res["techniques"]],
        })

    n = len(rows)
    intent_model_acc = float(accuracy_score([r["intent"] for r in rows], intent_pipe.predict(texts)))
    return {
        "n_messages": n,
        "note": ("Hand-written messages labeled by the project team. Tiny sample, and it was consulted while "
                 "refining the rule patterns, so it is NOT a blind test. Indicative only."),
        "techniques": {
            "rules_only": multilabel_scores(y_true, y_rules, labels),
            "model_only": multilabel_scores(y_true, y_model, labels),
            "hybrid": multilabel_scores(y_true, y_hybrid, labels),
        },
        "intent_accuracy": {"model_only": round(intent_model_acc, 3), "hybrid": round(intent_hits / n, 3)},
        "target_action_accuracy": round(action_hits / n, 3),
        "risk_level_exact": round(level_exact / n, 3),
        "risk_level_within_one": round(level_within_one / n, 3),
        "benign_classified_low": f"{benign_low}/{benign_total}",
        "per_message": per_message,
    }


def main() -> None:
    if not SYNTHETIC.exists():
        print("Synthetic dataset missing - generating it...")
        subprocess.check_call([sys.executable, str(PROJECT_DIR / "data" / "scripts" / "generate_dataset.py")])

    rows = read_csv(SYNTHETIC)
    texts = [r["text"] for r in rows]
    tech_labels = [split_labels(r["technique_labels"]) for r in rows]
    intents = [r["intent"] for r in rows]

    mlb = MultiLabelBinarizer(classes=TECHNIQUE_IDS)
    Y = mlb.fit_transform(tech_labels)
    idx = np.arange(len(rows))
    tr, te = train_test_split(idx, test_size=0.2, random_state=42, stratify=intents)

    print(f"Training technique classifier on {len(tr)} rows ...")
    tech_pipe = Pipeline([
        ("features", features()),
        ("clf", OneVsRestClassifier(LogisticRegression(C=4.0, max_iter=2000, class_weight="balanced"))),
    ])
    tech_pipe.fit([texts[i] for i in tr], Y[tr])
    y_pred = (tech_pipe.predict_proba([texts[i] for i in te]) >= 0.5).astype(int)
    tech_metrics = multilabel_scores(Y[te], y_pred, list(mlb.classes_))

    print("Training intent classifier ...")
    intent_pipe = Pipeline([
        ("features", features()),
        ("clf", LogisticRegression(C=4.0, max_iter=2000, class_weight="balanced")),
    ])
    intent_pipe.fit([texts[i] for i in tr], [intents[i] for i in tr])
    intent_pred = intent_pipe.predict([texts[i] for i in te])
    intent_true = [intents[i] for i in te]
    intent_metrics = {
        "accuracy": round(float(accuracy_score(intent_true, intent_pred)), 3),
        "macro_f1": round(float(f1_score(intent_true, intent_pred, average="macro", zero_division=0)), 3),
    }

    OUT.mkdir(parents=True, exist_ok=True)
    joblib.dump({"pipeline": tech_pipe, "labels": list(mlb.classes_)}, OUT / "technique_clf.joblib")
    joblib.dump({"pipeline": intent_pipe, "labels": list(intent_pipe.classes_)}, OUT / "intent_clf.joblib")

    print("Evaluating on curated hand-labeled set ...")
    curated = evaluate_curated(tech_pipe, intent_pipe, mlb)

    metrics = {
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": "TF-IDF (word 1-2 + char 3-5) + Logistic Regression (one-vs-rest for techniques)",
        "dataset": {
            "file": str(SYNTHETIC.relative_to(PROJECT_DIR)).replace("\\", "/"),
            "type": "synthetic (template-generated)",
            "rows": len(rows),
            "train_rows": len(tr),
            "test_rows": len(te),
        },
        "synthetic_test": {
            "note": "Held-out split of the same synthetic generator - measures fit to phrase banks, NOT real-world accuracy.",
            "techniques": tech_metrics,
            "intent": intent_metrics,
        },
        "curated_eval": curated,
    }
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    c = curated["techniques"]
    print("\n=== Results ===")
    print(f"Synthetic test  - technique micro-F1 {tech_metrics['micro_f1']}, intent acc {intent_metrics['accuracy']}")
    print(f"Curated ({curated['n_messages']} msgs) - technique micro-F1: rules {c['rules_only']['micro_f1']} | "
          f"model {c['model_only']['micro_f1']} | hybrid {c['hybrid']['micro_f1']}")
    print(f"Curated - intent acc (hybrid) {curated['intent_accuracy']['hybrid']}, action acc {curated['target_action_accuracy']}, "
          f"risk level within one {curated['risk_level_within_one']}, benign LOW {curated['benign_classified_low']}")
    print(f"Saved models + metrics to {OUT}")


if __name__ == "__main__":
    main()
