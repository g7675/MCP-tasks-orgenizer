# tasks-mcp

A local MCP server (Python, stdio) that manages tasks stored as files in
`Desktop/TASKS` and builds a readable HTML board (`index.html`).

## Structure
    src/tasks_mcp/
      __main__.py    entry point, logging
      server.py      wiring and automatic tool loading
      config.py      settings
      models.py      task data and validation
      storage.py     files (replaceable)
      service.py     business logic, no MCP
      render.py      HTML board
      errors.py      structured results
      tools/         MCP layer, one file per feature
    tests/

Flow: host -> tools -> service -> storage / render

## Install (Python 3.10+)
    python -m venv venv
    venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
    pip install -e ".[dev]"

## Test
    pytest
    npx @modelcontextprotocol/inspector venv\Scripts\python.exe -m tasks_mcp

## Connect to a coding agent
Cursor, in `.cursor/mcp.json` (use your full path):

```json
{
  "mcpServers": {
    "tasks": {
      "command": "C:\\tasks-mcp\\venv\\Scripts\\python.exe",
      "args": ["-m", "tasks_mcp"]
    }
  }
}
```

Claude Code:

    claude mcp add tasks -- /full/path/venv/bin/python -m tasks_mcp

Set `TASKS_DIR` to store tasks in another folder.

## Extending
**New tool:** add a file in `tools/`, for example `tools/search.py`. It is
loaded automatically.

```python
from ..errors import run

def register(mcp, service):
    @mcp.tool()
    def search_tasks(text: str) -> dict:
        """Find tasks by title. Use when: the user looks for a task by name."""
        return run(lambda: [t.model_dump() for t in service.list()
                            if text.lower() in t.title.lower()])
```

**New field:** add it to `models.py`, then to the tool parameters and `render.py`.

**Other storage (SQLite, API):** implement the methods of `TaskStorage`
and pass your class in `server.py`.
