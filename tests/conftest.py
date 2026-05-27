from pathlib import Path
import pytest

FONT_PATH = str(Path(__file__).parent.parent / "fonts" / "DejaVuSans-Bold.ttf")

TEST_CONFIG = {
    "gitlab_url": "https://gitlab.test.local",
    "avatar_size": 200,
    "font_size_two": 80,
    "font_size_one": 100,
    "upload_delay_ms": 0,
    "webhook_port": 5123,
    "color_palette": [
        "#1565C0", "#00695C", "#AD1457", "#6A1B9A", "#E65100",
        "#2E7D32", "#4527A0", "#0277BD", "#558B2F", "#37474F",
    ],
}


@pytest.fixture
def test_config():
    return TEST_CONFIG.copy()


@pytest.fixture(autouse=True)
def env_vars(monkeypatch):
    monkeypatch.setenv("GITLAB_TOKEN", "glpat-test-token-xxx")
    monkeypatch.setenv("WEBHOOK_SECRET", "test-webhook-secret-123")
