"""Turns tasks into a readable right-to-left HTML page."""
import html
from datetime import date, datetime
from pathlib import Path

from .models import Task

STATUS_HE = {"in_progress": "בתהליך", "todo": "לביצוע", "done": "הושלם"}
PRIORITY_HE = {"low": "נמוכה", "medium": "בינונית", "high": "גבוהה"}

CSS = """
body{font-family:'Segoe UI',Arial,sans-serif;background:#f3f4f6;color:#1f2937;
     max-width:760px;margin:0 auto;padding:24px}
h2{margin-top:32px;font-size:1.1rem} .sub{color:#6b7280}
.card{background:#fff;border-radius:12px;padding:16px 20px;margin:12px 0;
      box-shadow:0 1px 4px rgba(0,0,0,.08);border-right:6px solid}
.high{border-right-color:#dc2626} .medium{border-right-color:#f59e0b}
.low{border-right-color:#10b981}
.card h3{margin:0 0 6px} .card p{white-space:pre-wrap;margin:6px 0}
.meta{font-size:.85rem;color:#6b7280} .late{color:#dc2626;font-weight:bold}
.done{opacity:.6} .done h3{text-decoration:line-through}
"""


class HtmlBoard:
    def __init__(self, path: Path) -> None:
        self.path = path

    def _card(self, t: Task) -> str:
        due = date.fromisoformat(t.due).strftime("%d/%m/%Y") if t.due else "ללא תאריך"
        if t.due and t.status != "done" and date.fromisoformat(t.due) < date.today():
            due = f'<span class="late">{due} (באיחור)</span>'
        done = " done" if t.status == "done" else ""
        return (
            f'<div class="card {t.priority}{done}"><h3>{html.escape(t.title)}</h3>'
            f"<p>{html.escape(t.details)}</p>"
            f'<div class="meta">#{t.id} · להגשה: {due} · '
            f"עדיפות {PRIORITY_HE[t.priority]}</div></div>"
        )

    def write(self, tasks: list[Task]) -> Path:
        body = ""
        for status, label in STATUS_HE.items():
            group = [t for t in tasks if t.status == status]
            if group:
                body += f"<h2>{label} ({len(group)})</h2>" + "".join(map(self._card, group))
        now = datetime.now().strftime("%d/%m/%Y %H:%M")
        self.path.write_text(
            '<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>המשימות שלי</title><style>{CSS}</style></head><body>"
            f'<h1>המשימות שלי</h1><div class="sub">עודכן: {now}</div>'
            f'{body or "<p>אין משימות.</p>"}</body></html>',
            encoding="utf-8",
        )
        return self.path
