import os
import pytest
import yaml
from pathlib import Path

from config_loader import load_config, get_env


def test_load_config_reads_yaml(tmp_path):
    cfg = tmp_path / "config.yaml"
    cfg.write_text("gitlab_url: https://git.example.com\navatar_size: 200\n")
    result = load_config(str(cfg))
    assert result["gitlab_url"] == "https://git.example.com"
    assert result["avatar_size"] == 200


def test_load_config_default_path_exists(tmp_path, monkeypatch):
    cfg = tmp_path / "config.yaml"
    cfg.write_text("gitlab_url: https://git.example.com\n")
    monkeypatch.chdir(tmp_path)
    result = load_config()
    assert result["gitlab_url"] == "https://git.example.com"


def test_get_env_returns_value(monkeypatch):
    monkeypatch.setenv("MY_TEST_VAR", "hello")
    assert get_env("MY_TEST_VAR") == "hello"


def test_get_env_raises_when_missing(monkeypatch):
    monkeypatch.delenv("MY_TEST_VAR", raising=False)
    with pytest.raises(RuntimeError, match="MY_TEST_VAR"):
        get_env("MY_TEST_VAR")
