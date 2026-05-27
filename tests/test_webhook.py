from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest
from tests.conftest import TEST_CONFIG

from webhook_server import create_app


@pytest.fixture
def mock_client():
    c = MagicMock()
    c.upload_avatar.return_value = None
    return c


@pytest.fixture
def http(mock_client, test_config):
    app = create_app(test_config, mock_client)
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c, mock_client


def test_missing_token_returns_403(http):
    client, _ = http
    resp = client.post("/hook", json={"event_name": "user_create", "user_id": 1})
    assert resp.status_code == 403


def test_wrong_token_returns_403(http):
    client, _ = http
    resp = client.post(
        "/hook",
        json={"event_name": "user_create", "user_id": 1},
        headers={"X-Gitlab-Token": "wrong-secret"},
    )
    assert resp.status_code == 403


def test_unknown_event_returns_200_ignored(http):
    client, _ = http
    resp = client.post(
        "/hook",
        json={"event_name": "project_create", "project_id": 99},
        headers={"X-Gitlab-Token": "test-webhook-secret-123"},
    )
    assert resp.status_code == 200
    assert resp.json["status"] == "ignored"


def test_missing_user_id_returns_400(http):
    client, _ = http
    resp = client.post(
        "/hook",
        json={"event_name": "user_create"},
        headers={"X-Gitlab-Token": "test-webhook-secret-123"},
    )
    assert resp.status_code == 400


def test_user_create_skips_custom_avatar(http):
    client, mock_gl = http
    mock_gl.fetch_user.return_value = {
        "id": 41, "username": "js", "name": "John Smith",
        "avatar_url": "https://gitlab.example.com/uploads/-/system/user/avatar/41/photo.jpg",
    }
    resp = client.post(
        "/hook",
        json={"event_name": "user_create", "user_id": 41},
        headers={"X-Gitlab-Token": "test-webhook-secret-123"},
    )
    assert resp.status_code == 200
    assert resp.json["status"] == "skipped"
    mock_gl.upload_avatar.assert_not_called()


def test_user_create_uploads_avatar_for_default_user(http):
    client, mock_gl = http
    mock_gl.fetch_user.return_value = {
        "id": 41, "username": "js", "name": "John Smith",
        "avatar_url": "https://secure.gravatar.com/avatar/abc123",
    }
    fake_png = BytesIO(b"fake-png")
    with patch("webhook_server.generate_png", return_value=fake_png):
        resp = client.post(
            "/hook",
            json={"event_name": "user_create", "user_id": 41},
            headers={"X-Gitlab-Token": "test-webhook-secret-123"},
        )
    assert resp.status_code == 200
    assert resp.json["status"] == "ok"
    mock_gl.upload_avatar.assert_called_once_with(41, fake_png)


def test_user_rename_uploads_avatar_for_default_user(http):
    client, mock_gl = http
    mock_gl.fetch_user.return_value = {
        "id": 42, "username": "ja", "name": "John Anderson",
        "avatar_url": "https://secure.gravatar.com/avatar/def456",
    }
    fake_png = BytesIO(b"fake-png")
    with patch("webhook_server.generate_png", return_value=fake_png):
        resp = client.post(
            "/hook",
            json={"event_name": "user_rename", "user_id": 42, "old_username": "john"},
            headers={"X-Gitlab-Token": "test-webhook-secret-123"},
        )
    assert resp.status_code == 200
    assert resp.json["status"] == "ok"


def test_user_rename_skips_custom_avatar(http):
    client, mock_gl = http
    mock_gl.fetch_user.return_value = {
        "id": 42, "username": "ja", "name": "John Anderson",
        "avatar_url": "https://gitlab.example.com/uploads/-/system/user/avatar/42/photo.jpg",
    }
    resp = client.post(
        "/hook",
        json={"event_name": "user_rename", "user_id": 42, "old_username": "john"},
        headers={"X-Gitlab-Token": "test-webhook-secret-123"},
    )
    assert resp.status_code == 200
    assert resp.json["status"] == "skipped"
