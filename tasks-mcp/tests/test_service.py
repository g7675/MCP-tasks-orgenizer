"""Business logic."""
import pytest
from pydantic import ValidationError

from tasks_mcp.errors import TaskNotFound


def test_sort_by_date_then_priority(service):
    service.add(title="no date")
    service.add(title="late low", due="2027-01-02", priority="low")
    service.add(title="late high", due="2027-01-02", priority="high")
    service.add(title="soon", due="2027-01-01", priority="low")
    assert [t.title for t in service.list()] == ["soon", "late high", "late low", "no date"]


def test_filter_by_status(service):
    service.add(title="a")
    done = service.add(title="b")
    service.update(done.id, status="done")
    assert [t.title for t in service.list("done")] == ["b"]


def test_partial_update(service):
    task = service.add(title="a", details="keep", due="2027-01-01")
    updated = service.update(task.id, title="b", details=None)
    assert (updated.title, updated.details, updated.due) == ("b", "keep", "2027-01-01")
    assert service.update(task.id, due="").due == ""


def test_failed_update_changes_nothing(service):
    task = service.add(title="a")
    with pytest.raises(ValidationError):
        service.update(task.id, title="b", due="bad")
    assert service.get(task.id) == task


def test_failed_add_saves_nothing(service):
    with pytest.raises(ValidationError):
        service.add(title="")
    assert service.list() == []


@pytest.mark.parametrize("action", ["get", "update", "delete"])
def test_unknown_id(service, action):
    with pytest.raises(TaskNotFound):
        getattr(service, action)(99)


def test_page_follows_changes(service):
    page = service.board.path
    task = service.add(title="unique-title")
    assert "unique-title" in page.read_text(encoding="utf-8")
    service.delete(task.id)
    assert "unique-title" not in page.read_text(encoding="utf-8")
