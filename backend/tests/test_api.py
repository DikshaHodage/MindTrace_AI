"""API + engine tests, mapped to the blueprint's testing checklist (section 19)."""

from __future__ import annotations

import socket

import pytest
from fastapi.testclient import TestClient

from app.database import db

PHISHING = "URGENT: Your bank account will be blocked today. Verify your KYC immediately using the link below."
INVESTMENT = "Only smart investors are buying this stock. Don't miss this once-in-a-lifetime opportunity. Invest TODAY before prices go up!"
NORMAL = "Your appointment is scheduled for Monday at 10 AM. Please arrive 10 minutes early."


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    db.set_db_path(tmp_path_factory.mktemp("db") / "test.db")
    from app.main import app

    with TestClient(app) as c:
        yield c


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok" and body["database"] == "ok"
    assert "status" in body["models"]


def test_normal_message_is_low_risk(client):
    r = client.post("/api/analyze", json={"text": NORMAL, "store": False}).json()
    assert r["risk"]["level"] == "LOW"
    assert r["techniques"] == []


def test_manipulative_message_has_multiple_techniques(client):
    r = client.post("/api/analyze", json={"text": INVESTMENT, "store": False}).json()
    ids = {t["id"] for t in r["techniques"]}
    assert {"fomo", "urgency", "status", "scarcity"} <= ids
    assert r["risk"]["score"] >= 61
    assert r["target_action"]["action"] == "INVEST"
    assert "Fear" in r["emotion"]["target_emotion_label"]


def test_phishing_detection(client):
    r = client.post("/api/analyze", json={"text": PHISHING, "store": False}).json()
    ids = {t["id"] for t in r["techniques"]}
    assert {"urgency", "fear_appeal", "authority"} <= ids
    assert r["risk"]["level"] == "CRITICAL"
    assert r["intent"]["primary"] in {"request_personal_info", "request_credentials"}
    assert r["target_action"]["action"] == "DISCLOSE"


def test_emotion_structure(client):
    r = client.post("/api/analyze", json={"text": PHISHING, "store": False}).json()
    scores = r["emotion"]["scores"]
    assert len(scores) == 8
    assert all(0 <= s["score"] <= 1 for s in scores)


def test_entities(client):
    text = "Send Rs. 5,000 to support@paypa1.com or call +91 98765 43210 before Friday. Visit http://bit.ly/abc"
    r = client.post("/api/analyze", json={"text": text, "store": False}).json()
    labels = {e["label"] for e in r["entities"]}
    assert {"MONEY", "EMAIL", "PHONE", "URL", "DATE"} <= labels


def test_highlight_spans_match_text(client):
    r = client.post("/api/analyze", json={"text": INVESTMENT, "store": False}).json()
    assert r["highlights"]
    for h in r["highlights"]:
        assert INVESTMENT[h["start"]:h["end"]] == h["text"]


def test_score_is_deterministic(client):
    a = client.post("/api/analyze", json={"text": INVESTMENT, "store": False}).json()
    b = client.post("/api/analyze", json={"text": INVESTMENT, "store": False}).json()
    assert a["risk"] == b["risk"]
    total = sum(c["points"] for c in a["risk"]["components"]) + sum(x["points"] for x in a["risk"]["adjustments"])
    assert abs(min(100, total) - a["risk"]["score"]) <= 1


def test_url_analysis_never_connects(client, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("URL analysis attempted a network connection")

    monkeypatch.setattr(socket, "create_connection", forbidden)
    monkeypatch.setattr(socket, "getaddrinfo", forbidden)
    r = client.post("/api/analyze-url", json={"url": "http://paypa1-secure-login.xyz/verify?acct=1"}).json()
    assert r["visited"] is False
    assert r["risk_score"] >= 70
    names = {i["name"] for i in r["indicators"]}
    assert "Look-alike brand domain" in names


def test_official_url_low_risk(client):
    r = client.post("/api/analyze-url", json={"url": "https://www.google.com/search?q=weather"}).json()
    assert r["risk_level"] == "LOW"


def test_history_store_get_delete(client):
    r = client.post("/api/analyze", json={"text": PHISHING, "store": True}).json()
    hid = r["id"]
    assert hid is not None
    listing = client.get("/api/history").json()
    assert any(item["id"] == hid for item in listing["items"])
    assert client.get(f"/api/history/{hid}").json()["risk"]["score"] == r["risk"]["score"]
    assert client.delete(f"/api/history/{hid}").status_code == 200
    assert client.get(f"/api/history/{hid}").status_code == 404


def test_store_false_does_not_save(client):
    before = client.get("/api/history").json()["total"]
    client.post("/api/analyze", json={"text": NORMAL, "store": False})
    assert client.get("/api/history").json()["total"] == before


def test_examples_and_techniques(client):
    ex = client.get("/api/examples").json()
    assert len(ex) >= 6
    for e in ex:
        assert client.post("/api/analyze", json={"text": e["text"], "store": False}).status_code == 200
    tech = client.get("/api/techniques").json()
    assert len(tech) == 15
    assert all("patterns" not in t for t in tech)


def test_empty_input(client):
    assert client.post("/api/analyze", json={"text": "   "}).status_code == 422
    assert client.post("/api/analyze", json={}).status_code == 422


def test_long_input(client):
    text = (INVESTMENT + " ") * 60  # ~7.5k chars
    r = client.post("/api/analyze", json={"text": text[:9999], "store": False})
    assert r.status_code == 200
    assert client.post("/api/analyze", json={"text": "a" * 10_001}).status_code == 422


def test_works_without_models(client):
    from app.ml.model_registry import registry

    saved = registry.technique_baseline, registry.intent_baseline
    registry.technique_baseline = registry.intent_baseline = None
    try:
        r = client.post("/api/analyze", json={"text": PHISHING, "store": False}).json()
        assert r["engine"]["technique_model"].startswith("none")
        assert r["risk"]["level"] in {"HIGH", "CRITICAL"}
    finally:
        registry.technique_baseline, registry.intent_baseline = saved


def test_stats(client):
    s = client.get("/api/stats").json()
    assert {"total", "average_risk", "levels", "techniques"} <= set(s)
