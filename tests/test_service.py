import asyncio

import pytest
from pydantic import ValidationError

from tasks_mcp.errors import TaskNotFound
from tasks_mcp.render import HtmlBoard
from tasks_mcp.server import create_server
from tasks_mcp.service import TaskService
from tasks_mcp.storage import FileStorage


@pytest.fixture
def service(tmp_path):
    return TaskService(FileStorage(tmp_path), HtmlBoard(tmp_path / "index.html"))


def test_add_update_delete(service):
    task = service.add(title="<b>", due="2026-12-17")
    assert "&lt;b&gt;" in service.board.path.read_text(encoding="utf-8")
    assert service.update(task.id, status="done").status == "done"
    service.delete(task.id)
    with pytest.raises(TaskNotFound):
        service.get(task.id)
    assert service.add(title="next").id == task.id + 1


@pytest.mark.parametrize("fields", [{"title": ""}, {"title": "a", "due": "bad"}])
def test_invalid_input(service, fields):
    with pytest.raises(ValidationError):
        service.add(**fields)


def test_all_tools_registered(tmp_path):
    names = {t.name for t in asyncio.run(create_server(tmp_path).list_tools())}
    assert names == {"add_task", "list_tasks", "read_task",
                     "update_task", "delete_task", "refresh_page"}
