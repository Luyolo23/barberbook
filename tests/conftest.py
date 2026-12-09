import pytest

from src.app import create_app
from tests.helpers import FIXED_NOW


@pytest.fixture
def app(tmp_path):
    """A fresh app on its own temporary SQLite file, with a frozen clock."""
    return create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "test.db"),
        "CLOCK": lambda: FIXED_NOW,
        # Keep API tests deterministic even when a frontend build exists locally.
        "FRONTEND_DIST": str(tmp_path / "frontend-dist"),
    })


@pytest.fixture
def client(app):
    return app.test_client()
