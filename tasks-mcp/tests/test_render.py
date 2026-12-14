"""HTML page."""
from tasks_mcp.models import Task
from tasks_mcp.render import HtmlBoard


def page(tmp_path, *tasks):
    return HtmlBoard(tmp_path / "index.html").write(list(tasks)).read_text(encoding="utf-8")


def test_empty(tmp_path):
    text = page(tmp_path)
    assert "אין משימות" in text and 'dir="rtl"' in text


def test_html_is_escaped(tmp_path):
    text = page(tmp_path, Task(id=1, title="<script>x</script>", details="<img src=x>"))
    assert "<script>" not in text and "<img" not in text


def test_late_mark(tmp_path):
    assert "(באיחור)" in page(tmp_path, Task(id=1, title="a", due="2000-01-01"))
    assert "(באיחור)" not in page(tmp_path, Task(id=1, title="a", due="2999-01-01"))
    assert "(באיחור)" not in page(tmp_path, Task(id=1, title="a", due="2000-01-01", status="done"))
