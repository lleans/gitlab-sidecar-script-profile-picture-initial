from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest
from gitlab_client import GitLabClient


@pytest.fixture
def client():
    return GitLabClient("https://gitlab.test.local", "test-token", upload_delay_ms=0)


def _mock_response(json_data):
    m = MagicMock()
    m.raise_for_status = MagicMock()
    m.json.return_value = json_data
    return m


def test_fetch_all_users_single_page(client):
    users = [{"id": 1, "username": "alice", "name": "Alice", "avatar_url": "https://gravatar.com/x"}]

    def side_effect(url, **kwargs):
        page = kwargs["params"]["page"]
        return _mock_response(users if page == 1 else [])

    with patch("requests.get", side_effect=side_effect):
        result = client.fetch_all_users()

    assert result == users


def test_fetch_all_users_paginates(client):
    page1 = [{"id": i} for i in range(100)]
    page2 = [{"id": i} for i in range(100, 145)]

    def side_effect(url, **kwargs):
        page = kwargs["params"]["page"]
        return _mock_response({1: page1, 2: page2, 3: []}.get(page, []))

    with patch("requests.get", side_effect=side_effect):
        result = client.fetch_all_users()

    assert len(result) == 145


def test_fetch_user_calls_correct_url(client):
    user = {"id": 41, "username": "js", "name": "John Smith", "avatar_url": "https://gravatar.com/x"}

    with patch("requests.get", return_value=_mock_response(user)) as mock_get:
        result = client.fetch_user(41)

    assert result == user
    assert mock_get.call_args[0][0] == "https://gitlab.test.local/api/v4/users/41"


def test_upload_avatar_calls_correct_url(client):
    png = BytesIO(b"fake-png-bytes")

    with patch("requests.put", return_value=_mock_response({})) as mock_put:
        client.upload_avatar(41, png)

    assert mock_put.call_args[0][0] == "https://gitlab.test.local/api/v4/users/41"


def test_upload_avatar_sends_multipart_with_avatar_field(client):
    png = BytesIO(b"fake-png-bytes")

    with patch("requests.put", return_value=_mock_response({})) as mock_put:
        client.upload_avatar(41, png)

    files = mock_put.call_args[1]["files"]
    assert "avatar" in files
    name, data, mime = files["avatar"]
    assert name == "avatar.png"
    assert mime == "image/png"


def test_upload_avatar_sends_private_token_header(client):
    png = BytesIO(b"fake-png-bytes")

    with patch("requests.put", return_value=_mock_response({})) as mock_put:
        client.upload_avatar(41, png)

    headers = mock_put.call_args[1]["headers"]
    assert headers["PRIVATE-TOKEN"] == "test-token"
