"""Builds the server and wires the layers together."""
import importlib
import pkgutil
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from . import config, tools
from .render import HtmlBoard
from .service import TaskService
from .storage import FileStorage


def create_server(root: Path | None = None) -> FastMCP:
    root = root or config.tasks_dir()
    service = TaskService(FileStorage(root), HtmlBoard(root / "index.html"))
    service.refresh()
    mcp = FastMCP("tasks")
    # Every module in tools/ that has register() is loaded automatically.
    for module in pkgutil.iter_modules(tools.__path__):
        importlib.import_module(f"{tools.__name__}.{module.name}").register(mcp, service)
    return mcp
