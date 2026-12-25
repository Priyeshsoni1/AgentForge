"""Shared fixtures: tests never use a real database, Redis or API key."""

import pytest

from agentforge.core.config import settings
from agentforge.core.security import get_current_owner
from agentforge.main import app


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch):
    monkeypatch.setattr(settings, "environment", "development")
    monkeypatch.setattr(settings, "database_url", None)
    monkeypatch.setattr(settings, "redis_url", None)
    monkeypatch.setattr(settings, "openrouter_api_key", None)


@pytest.fixture(autouse=True)
def signed_in_owner(request):
    """Sign requests in as a test owner, except in the authentication tests."""
    if request.module.__name__.endswith("test_security"):
        yield
        return

    app.dependency_overrides[get_current_owner] = lambda: "test-owner"
    yield
    app.dependency_overrides.pop(get_current_owner, None)
