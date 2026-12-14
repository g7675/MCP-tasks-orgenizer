"""Folder location and structured errors."""
from pathlib import Path

import pytest

from tasks_mcp import config
from tasks_mcp.errors import TaskNotFound, run
from tasks_mcp.models import Task
from tasks_mcp.storage import CorruptedTask


def test_tasks_dir_from_env(monkeypatch, tmp_path):
    monkeypatch.setenv("TASKS_DIR", str(tmp_path))
    assert config.tasks_dir() == tmp_path


def test_tasks_dir_onedrive(monkeypatch, tmp_path):
    (tmp_path / "Desktop").mkdir()
    monkeypatch.delenv("TASKS_DIR", raising=False)
    monkeypatch.setenv("OneDrive", str(tmp_path))
    assert config.tasks_dir() == tmp_path / "Desktop" / "TASKS"


def test_tasks_dir_default(monkeypatch):
    monkeypatch.delenv("TASKS_DIR", raising=False)
    monkeypatch.delenv("OneDrive", raising=False)
    assert config.tasks_dir() == Path.home() / "Desktop" / "TASKS"


def raiser(error):
    def action():
        raise error
    return action


@pytest.mark.parametrize("action, code", [
    (raiser(TaskNotFound("x")), "NOT_FOUND"),
    (lambda: Task(id=1, title=""), "INVALID_INPUT"),
    (raiser(CorruptedTask("x")), "STORAGE_ERROR"),
    (raiser(PermissionError("locked")), "STORAGE_ERROR"),
    (raiser(OSError("disk full")), "STORAGE_ERROR"),
])
def test_error_codes(action, code):
    result = run(action)
    assert result["ok"] is False
    assert result["error"]["code"] == code
    assert result["error"]["message"] and result["error"]["hint"]


def test_success():
    assert run(lambda: 5) == {"ok": True, "data": 5}
