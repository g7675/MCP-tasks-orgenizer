"""Files on disk, including damaged ones."""
import pytest

from tasks_mcp.errors import TaskNotFound
from tasks_mcp.models import Task
from tasks_mcp.storage import CorruptedTask


def test_save_and_read_hebrew(storage):
    storage.save(Task(id=1, title="מתמטיקה", details="שורה\nשנייה"))
    assert storage.get(1).title == "מתמטיקה"


def test_missing_task(storage):
    with pytest.raises(TaskNotFound):
        storage.get(99)
    with pytest.raises(TaskNotFound):
        storage.delete(99)


@pytest.mark.parametrize("content", [b"", b"{not json", b'{"id": 1}', b"\xff\xfe\x00"])
def test_damaged_file(storage, content):
    (storage.root / "task-001.json").write_bytes(content)
    storage.save(Task(id=2, title="good"))
    assert [t.id for t in storage.all()] == [2]
    with pytest.raises(CorruptedTask):
        storage.get(1)
    assert storage.next_id() == 3


def test_delete_moves_to_trash(storage):
    storage.save(Task(id=1, title="a"))
    storage.delete(1)
    assert (storage.trash / "task-001.json").exists()
    assert storage.all() == []


def test_ids_are_not_reused(storage):
    assert storage.next_id() == 1
    storage.save(Task(id=1, title="a"))
    storage.delete(1)
    assert storage.next_id() == 2


def test_foreign_files_are_ignored(storage):
    (storage.root / "task-abc.json").write_text("x", encoding="utf-8")
    (storage.root / "notes.txt").write_text("x", encoding="utf-8")
    assert storage.all() == []
    assert storage.next_id() == 1
