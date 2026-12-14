"""Input validation."""
import pytest
from pydantic import ValidationError

from tasks_mcp.models import Task


def test_defaults():
    task = Task(id=1, title="a")
    assert (task.details, task.due, task.priority, task.status) == ("", "", "medium", "todo")


def test_limits_are_accepted():
    Task(id=1, title="a" * 200, details="b" * 4000, due="2028-02-29")


@pytest.mark.parametrize("fields", [
    {"title": ""},
    {"title": "   "},
    {"title": "a" * 201},
    {"title": "a", "details": "b" * 4001},
    {"title": "a", "due": "tomorrow"},
    {"title": "a", "due": "17/12/2026"},
    {"title": "a", "due": "20261217"},
    {"title": "a", "due": "2026-W51-4"},
    {"title": "a", "due": "2026-13-01"},
    {"title": "a", "due": "2027-02-29"},
    {"title": "a", "priority": "urgent"},
    {"title": "a", "status": "finished"},
])
def test_rejected(fields):
    with pytest.raises(ValidationError):
        Task(id=1, **fields)
