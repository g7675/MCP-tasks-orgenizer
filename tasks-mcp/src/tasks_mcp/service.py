"""Business logic. Knows nothing about MCP."""
from .models import Task
from .render import HtmlBoard
from .storage import TaskStorage

PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}


class TaskService:
    def __init__(self, storage: TaskStorage, board: HtmlBoard) -> None:
        self.storage = storage
        self.board = board

    def list(self, status: str | None = None) -> list[Task]:
        tasks = [t for t in self.storage.all() if status is None or t.status == status]
        return sorted(tasks, key=lambda t: (t.due or "9999", PRIORITY_ORDER[t.priority], t.id))

    def get(self, task_id: int) -> Task:
        return self.storage.get(task_id)

    def add(self, **fields) -> Task:
        task = Task(id=self.storage.next_id(), **fields)
        self.storage.save(task)
        self.refresh()
        return task

    def update(self, task_id: int, **changes) -> Task:
        old = self.storage.get(task_id)
        given = {k: v for k, v in changes.items() if v is not None}
        task = Task.model_validate({**old.model_dump(), **given})
        self.storage.save(task)
        self.refresh()
        return task

    def delete(self, task_id: int) -> None:
        self.storage.delete(task_id)
        self.refresh()

    def refresh(self) -> str:
        return str(self.board.write(self.list()))
