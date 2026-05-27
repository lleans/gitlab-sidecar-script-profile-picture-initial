from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest
from tests.conftest import TEST_CONFIG

from avatar_gen import _process_user, run_bulk, run_user


@pytest.fixture
def mock_client():
    c = MagicMock()
    c.upload_avatar.return_value = None
    return c


def test_process_user_skips_custom_avatar(mock_client, test_config):
    user = {
        "id": 1, "username": "alice", "name": "Alice B",
        "avatar_url": "https://gitlab.example.com/uploads/-/system/user/avatar/1/photo.jpg",
    }
    with patch("avatar_gen.generate_png") as mock_png:
        result = _process_user(mock_client, user, test_config)
    assert result is False
    mock_png.assert_not_called()
    mock_client.upload_avatar.assert_not_called()


def test_process_user_uploads_for_gravatar(mock_client, test_config):
    user = {
        "id": 1, "username": "alice", "name": "Alice Brown",
        "avatar_url": "https://secure.gravatar.com/avatar/abc",
    }
    fake_png = BytesIO(b"png")
    with patch("avatar_gen.generate_png", return_value=fake_png):
        result = _process_user(mock_client, user, test_config)
    assert result is True
    mock_client.upload_avatar.assert_called_once_with(1, fake_png)


def test_process_user_force_ignores_custom_avatar(mock_client, test_config):
    user = {
        "id": 1, "username": "alice", "name": "Alice Brown",
        "avatar_url": "https://gitlab.example.com/uploads/-/system/user/avatar/1/photo.jpg",
    }
    fake_png = BytesIO(b"png")
    with patch("avatar_gen.generate_png", return_value=fake_png):
        result = _process_user(mock_client, user, test_config, force=True)
    assert result is True
    mock_client.upload_avatar.assert_called_once_with(1, fake_png)


def test_process_user_derives_correct_initials(mock_client, test_config):
    user = {
        "id": 5, "username": "mclark", "name": "Mary Anne Clark",
        "avatar_url": "https://gravatar.com/x",
    }
    fake_png = BytesIO(b"png")
    with patch("avatar_gen.generate_png", return_value=fake_png) as mock_png:
        _process_user(mock_client, user, test_config)
    initials_arg = mock_png.call_args[0][0]
    assert initials_arg == "MC"


def test_run_bulk_skips_custom_avatar_users(mock_client, test_config):
    users = [
        {"id": 1, "username": "alice", "name": "Alice B", "avatar_url": "https://gravatar.com/a"},
        {"id": 2, "username": "bob", "name": "Bob C",
         "avatar_url": "https://gitlab.example.com/uploads/-/system/user/avatar/2/photo.jpg"},
    ]
    mock_client.fetch_all_users.return_value = users
    with patch("avatar_gen.generate_png", return_value=BytesIO(b"png")):
        run_bulk(mock_client, test_config)
    assert mock_client.upload_avatar.call_count == 1
    assert mock_client.upload_avatar.call_args[0][0] == 1


def test_run_user_fetches_then_processes(mock_client, test_config):
    user = {"id": 5, "username": "carol", "name": "Carol D", "avatar_url": "https://gravatar.com/c"}
    mock_client.fetch_user.return_value = user
    with patch("avatar_gen.generate_png", return_value=BytesIO(b"png")):
        run_user(mock_client, 5, test_config)
    mock_client.fetch_user.assert_called_once_with(5)
    mock_client.upload_avatar.assert_called_once()


def test_run_user_force_uploads_regardless(mock_client, test_config):
    user = {
        "id": 5, "username": "carol", "name": "Carol D",
        "avatar_url": "https://gitlab.example.com/uploads/-/system/user/avatar/5/photo.jpg",
    }
    mock_client.fetch_user.return_value = user
    with patch("avatar_gen.generate_png", return_value=BytesIO(b"png")):
        run_user(mock_client, 5, test_config, force=True)
    mock_client.upload_avatar.assert_called_once()
