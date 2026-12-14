import pytest

from tasks_mcp.render import HtmlBoard
from tasks_mcp.service import TaskService
from tasks_mcp.storage import FileStorage


@pytest.fixture
def storage(tmp_path):
    return FileStorage(tmp_path)


@pytest.fixture
def service(storage, tmp_path):
    return TaskService(storage, HtmlBoard(tmp_path / "index.html"))
