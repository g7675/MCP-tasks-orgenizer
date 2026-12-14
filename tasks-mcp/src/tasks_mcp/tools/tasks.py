"""Task tools."""
from mcp.server.fastmcp import FastMCP

from ..config import MAX_RESULTS, PREVIEW_CHARS
from ..errors import run
from ..models import Priority, Status
from ..service import TaskService


def register(mcp: FastMCP, service: TaskService) -> None:
    @mcp.tool()
    def add_task(title: str, details: str = "", due: str = "",
                 priority: Priority = "medium") -> dict:
        """Create a new task.

        Use when: the user wants to add or remember something to do.
        due: YYYY-MM-DD, or empty. Returns {ok, data: task} or {ok: false, error}.
        """
        return run(lambda: service.add(
            title=title, details=details, due=due, priority=priority).model_dump())

    @mcp.tool()
    def list_tasks(status: Status | None = None, limit: int = 20) -> dict:
        """List tasks sorted by due date, with shortened details.

        Use when: the user asks what is open or urgent, or you need a task id.
        limit: 1-50. Returns {ok, data: {total, tasks}}.
        """
        def action():
            found = service.list(status)
            shown = found[:max(1, min(limit, MAX_RESULTS))]
            return {"total": len(found), "tasks": [
                {**t.model_dump(), "details": t.details[:PREVIEW_CHARS]} for t in shown]}
        return run(action)

    @mcp.tool()
    def read_task(task_id: int) -> dict:
        """Read one task with its full details.

        Use when: you need the whole text of a task whose id you know.
        Returns {ok, data: task}, or error NOT_FOUND.
        """
        return run(lambda: service.get(task_id).model_dump())

    @mcp.tool()
    def update_task(task_id: int, title: str | None = None, details: str | None = None,
                    due: str | None = None, priority: Priority | None = None,
                    status: Status | None = None) -> dict:
        """Change fields of a task. Fields not given stay as they are.

        Use when: the user edits, starts or finishes a task.
        due: YYYY-MM-DD, or "" to remove it. Returns {ok, data: task} or error.
        """
        return run(lambda: service.update(
            task_id, title=title, details=details, due=due,
            priority=priority, status=status).model_dump())

    @mcp.tool()
    def delete_task(task_id: int) -> dict:
        """Delete a task (it moves to the trash folder).

        Use when: the user explicitly asks to delete a task. For finished tasks
        use update_task with status="done". Returns {ok} or error NOT_FOUND.
        """
        return run(lambda: service.delete(task_id))
