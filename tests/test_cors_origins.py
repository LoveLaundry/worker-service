"""CORS allowlist resolution for worker-service (Phase 2.10)."""
import pytest

from worker_service import security

_ENV_VARS = ("ALLOWED_ORIGINS", "CORS_ORIGINS", "ENVIRONMENT", "APP_ENV", "DEBUG")


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for name in _ENV_VARS:
        monkeypatch.delenv(name, raising=False)


def test_default_is_production_origins_only():
    origins = security._cors_origins()
    assert "https://system-lovelaundry-lk.vercel.app" in origins
    assert not any(o.startswith("http://localhost") for o in origins)


def test_env_overrides_defaults(monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", "https://example.com,*,https://two.example.com")
    assert security._cors_origins() == [
        "https://example.com",
        "https://two.example.com",
    ]


def test_dev_environment_adds_localhost(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "development")
    origins = security._cors_origins()
    assert "http://localhost:5173" in origins


def test_production_environment_excludes_localhost(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    origins = security._cors_origins()
    assert not any(o.startswith("http://localhost") for o in origins)
