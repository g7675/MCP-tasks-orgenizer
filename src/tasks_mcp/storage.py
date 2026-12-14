"""Where tasks are kept. Replace this class to move to SQLite or a web API."""
import logging
import re
from pathlib import Path
from typing import Protocol

from .errors import TaskNotFound
from .models import Task

log = logging.getLogger(__name__)
FILE_NAME = re.compile(r"task-(\d+)\.json")


class CorruptedTask(Exception):
    pass


class TaskStorage(Protocol):
    def all(self) -> list[Task]: ...
    def get(self, task_id: int) -> Task: ...
    def save(self, task: Task) -> None: ...
    def delete(self, task_id: int) -> None: ...
    def next_id(self) -> int: ...


class FileStorage:
    """One JSON file per task. Deleted tasks move to trash/."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.trash = root / "trash"
        self.trash.mkdir(parents=True, exist_ok=True)

    def _path(self, task_id: int) -> Path:
        # Built from a number only, so it cannot leave the folder.
        return self.root / f"task-{int(task_id):03d}.json"

    def _read(self, path: Path) -> Task:
        try:
            return Task.model_validate_json(path.read_text(encoding="utf-8"))
        except ValueError as e:
            raise CorruptedTask(f"{path.name} is damaged") from e

    def all(self) -> list[Task]:
        tasks = []
        for path in self.root.glob("task-*.json"):
            try:
                tasks.append(self._read(path))
            except (OSError, CorruptedTask):
                log.warning("skipping unreadable file %s", path.name)
        return tasks

    def get(self, task_id: int) -> Task:
        path = self._path(task_id)
        if not path.exists():
            raise TaskNotFound(f"Task {task_id} not found")
        return self._read(path)

    def save(self, task: Task) -> None:
        self._path(task.id).write_text(task.model_dump_json(indent=2), encoding="utf-8")

    def delete(self, task_id: int) -> None:
        self.get(task_id)
        path = self._path(task_id)
        path.replace(self.trash / path.name)

    def next_id(self) -> int:
        # Includes the trash, so an id is never reused.
        files = [*self.root.glob("task-*.json"), *self.trash.glob("task-*.json")]
        ids = [int(m[1]) for p in files if (m := FILE_NAME.fullmatch(p.name))]
        return max(ids, default=0) + 1
