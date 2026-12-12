"""/health verifies DB reachability (503 when down); /live stays cheap."""
import os

os.environ.setdefault("MASTER_KEY", "test-only-master-key-0123456789abcdef")
os.environ.setdefault("JWT_SECRET", "test-only-jwt-secret-0123456789abcdef")
os.environ.setdefault("DATABASE_URL", "mongodb://127.0.0.1:27017")
os.environ.setdefault("MONGODB_MAIN_URI", "mongodb://127.0.0.1:27017")
os.environ.setdefault("MONGODB_MAIN_DB", "test_worker_db")
os.environ.setdefault("MONGODB_SECONDARY_URI", "mongodb://127.0.0.1:27017")
os.environ.setdefault("MONGODB_LOCAL_URI", "mongodb://127.0.0.1:27017")

import json

from worker_service import main as worker_main


async def test_live_is_cheap():
    assert await worker_main.live() == {"status": "ok"}


async def test_health_ok(monkeypatch):
    monkeypatch.setattr(worker_main, "_database_reachable", lambda: True)
    response = await worker_main.health()
    assert response.status_code == 200
    body = json.loads(response.body)
    assert body["status"] == "ok"
    assert body["security"]["rate_limiting"] is True


async def test_health_degraded_returns_503(monkeypatch):
    monkeypatch.setattr(worker_main, "_database_reachable", lambda: False)
    response = await worker_main.health()
    assert response.status_code == 503
    body = json.loads(response.body)
    assert body["status"] == "degraded"
