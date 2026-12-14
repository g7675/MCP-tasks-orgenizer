"""HTML board tool."""
from mcp.server.fastmcp import FastMCP

from ..errors import run
from ..service import TaskService


def register(mcp: FastMCP, service: TaskService) -> None:
    @mcp.tool()
    def refresh_page() -> dict:
        """Rebuild the HTML page of all tasks.

        Use when: the user wants to view the board or edited files by hand.
        Returns {ok, data: path of index.html}.
        """
        return run(service.refresh)
